import pytest

from tests.conftest import SAMPLE_VIDEO

pytestmark = pytest.mark.integration


def test_health(client):
    assert client.get("/health").json()["status"] == "ok"


def test_upload_flow(client):
    r = client.post("/api/jobs", json={"filename": "dadi halwa.mp4", "content_type": "video/mp4"})
    assert r.status_code == 200
    body = r.json()
    job_id, upload = body["job_id"], body["upload"]
    assert " " not in upload["url"]

    # starting before upload is rejected
    assert client.post(f"/api/jobs/{job_id}/start").status_code == 400

    path = upload["url"].replace("http://testserver", "")
    assert client.put(path, content=SAMPLE_VIDEO.read_bytes(), headers=upload["headers"]).status_code == 200

    job = client.post(f"/api/jobs/{job_id}/start").json()  # inline mode -> finished
    assert job["status"] == "DONE", job["error"]
    polled = client.get(f"/api/jobs/{job_id}").json()
    assert polled["recipe"]["title"] == "Gajar ka Halwa"
    assert polled["video_url"].endswith(".mp4")

    # frames are served
    frame = polled["recipe"]["steps"][0]["frame_url"].replace("http://testserver", "")
    assert client.get(frame).headers["content-type"] == "image/jpeg"
    # cannot start twice
    assert client.post(f"/api/jobs/{job_id}/start").status_code == 409


def test_sample_endpoint(client):
    job = client.post("/api/jobs/sample").json()
    assert job["status"] == "DONE" and job["recipe"]["steps"]


def test_errors(client):
    assert client.get("/api/jobs/doesnotexist").status_code == 404
    assert client.post("/api/jobs", json={"content_type": "application/pdf"}).status_code == 400
    assert client.put("/uploads/frames/x.jpg", content=b"x").status_code == 400
    assert client.get("/files/../../etc/passwd").status_code in (400, 404)
