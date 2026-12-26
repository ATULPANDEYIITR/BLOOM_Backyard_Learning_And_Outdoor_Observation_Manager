"""Application service layer for BLOOM_Backyard_Learning_And_Outdoor_Observation_Manager."""
from .models import ProjectRecord

class ProjectService:
    """Small in-memory service; replace the repository with durable storage as needed."""
    def __init__(self):
        self._records = {}

    def create(self, payload):
        record = ProjectRecord(data=dict(payload))
        self._records[record.id] = record
        return {"id": record.id, **record.data}

    def get(self, record_id):
        record = self._records.get(record_id)
        if record is None:
            raise KeyError(f"Record not found: {record_id}")
        return {"id": record.id, **record.data}

    def list(self):
        return [{"id": r.id, **r.data} for r in self._records.values()]
