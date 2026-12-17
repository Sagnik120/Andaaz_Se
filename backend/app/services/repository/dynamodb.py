import boto3

from app.models import Job
from app.models.job import utcnow

from .base import JobNotFound, JobRepository


class DynamoDBRepository(JobRepository):
    """Table schema: partition key `job_id` (String). The full job is stored as a JSON string
    in `payload` (avoids DynamoDB float/Decimal headaches); `status` is duplicated for querying."""

    def __init__(self, table_name: str, region: str, resource=None):
        ddb = resource or boto3.resource("dynamodb", region_name=region)
        self.table = ddb.Table(table_name)

    def save(self, job):
        job.updated_at = utcnow()
        self.table.put_item(Item={
            "job_id": job.job_id,
            "status": job.status.value,
            "updated_at": job.updated_at,
            "payload": job.model_dump_json(),
        })
        return job

    def get(self, job_id):
        item = self.table.get_item(Key={"job_id": job_id}).get("Item")
        if not item:
            raise JobNotFound(job_id)
        return Job.model_validate_json(item["payload"])
