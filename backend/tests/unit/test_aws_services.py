"""AWS adapters tested against moto / fakes: NO real AWS calls, NO cost."""
import json

import boto3
import pytest
from moto import mock_aws

from app.models import Job, JobStatus
from app.services.repository.dynamodb import DynamoDBRepository
from app.services.storage.s3 import S3Storage
from app.services.transcription.aws_transcribe import AwsTranscriber
from tests.conftest import make_transcribe_json

pytestmark = pytest.mark.aws
REGION = "ap-south-1"


@pytest.fixture(autouse=True)
def fake_creds(monkeypatch):
    for k, v in {"AWS_ACCESS_KEY_ID": "test", "AWS_SECRET_ACCESS_KEY": "test", "AWS_DEFAULT_REGION": REGION}.items():
        monkeypatch.setenv(k, v)


@pytest.fixture
def s3():
    with mock_aws():
        client = boto3.client("s3", region_name=REGION)
        client.create_bucket(Bucket="andaaz-test", CreateBucketConfiguration={"LocationConstraint": REGION})
        yield S3Storage("andaaz-test", REGION, client=client)


def test_s3_storage(s3, tmp_path):
    s3.put_bytes("frames/j/1.jpg", b"img", "image/jpeg")
    assert s3.exists("frames/j/1.jpg") and not s3.exists("nope")
    assert s3.get_bytes("frames/j/1.jpg") == b"img"
    assert s3.download_to("frames/j/1.jpg", tmp_path / "x.jpg").read_bytes() == b"img"
    assert "X-Amz-Signature" in s3.url_for("frames/j/1.jpg")
    target = s3.create_upload_target("videos/j/v.mp4", "video/mp4")
    assert target.method == "PUT" and "videos/j/v.mp4" in target.url


def test_s3_requires_bucket():
    with pytest.raises(ValueError):
        S3Storage("", REGION)


def test_dynamodb_repository():
    with mock_aws():
        ddb = boto3.resource("dynamodb", region_name=REGION)
        ddb.create_table(TableName="jobs", KeySchema=[{"AttributeName": "job_id", "KeyType": "HASH"}],
                         AttributeDefinitions=[{"AttributeName": "job_id", "AttributeType": "S"}],
                         BillingMode="PAY_PER_REQUEST")
        repo = DynamoDBRepository("jobs", REGION, resource=ddb)
        repo.save(Job(job_id="j1", video_key="videos/j1/v.mp4", status=JobStatus.TRANSCRIBING))
        assert repo.get("j1").status == JobStatus.TRANSCRIBING


class FakeTranscribe:
    def __init__(self, s3, statuses):
        self.s3, self.statuses, self.started = s3, list(statuses), None

    def start_transcription_job(self, **kw):
        self.started = kw
        self.s3.put_bytes(kw["OutputKey"], json.dumps(make_transcribe_json([(0, "ghee daalo .")])).encode())

    def get_transcription_job(self, TranscriptionJobName):
        return {"TranscriptionJob": {"TranscriptionJobStatus": self.statuses.pop(0), "FailureReason": "bad audio"}}


def test_aws_transcriber_polls_and_parses(s3):
    fake = FakeTranscribe(s3, ["IN_PROGRESS", "COMPLETED"])
    t = AwsTranscriber(s3, REGION, ["hi-IN", "en-IN"], poll_seconds=0, client=fake, sleep=lambda _: None)
    tr = t.transcribe("j1", "videos/j1/v.mp4")
    assert [w.text for w in tr.words] == ["ghee", "daalo"]
    assert fake.started["IdentifyMultipleLanguages"] is True
    assert fake.started["Media"]["MediaFileUri"] == "s3://andaaz-test/videos/j1/v.mp4"


def test_aws_transcriber_failure(s3):
    t = AwsTranscriber(s3, REGION, ["hi-IN"], client=FakeTranscribe(s3, ["FAILED"]), sleep=lambda _: None)
    with pytest.raises(RuntimeError, match="bad audio"):
        t.transcribe("j1", "k")


def test_aws_transcriber_needs_s3(tmp_path):
    from app.services.storage.local import LocalStorage
    with pytest.raises(ValueError):
        AwsTranscriber(LocalStorage(tmp_path, "http://x"), REGION, ["hi-IN"], client=object())
