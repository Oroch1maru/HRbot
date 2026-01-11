"""Simple in-memory job manager for async file uploads"""
import uuid
from typing import Dict, Optional
from datetime import datetime
from enum import Enum

class JobStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class UploadJob:
    def __init__(self, job_id: str, filename: str):
        self.job_id = job_id
        self.filename = filename
        self.status = JobStatus.PENDING
        self.progress = 0
        self.error: Optional[str] = None
        self.result: Optional[Dict] = None
        self.created_at = datetime.now()
    
    def to_dict(self):
        return {
            "job_id": self.job_id,
            "filename": self.filename,
            "status": self.status.value,
            "progress": self.progress,
            "error": self.error,
            "result": self.result
        }

class JobManager:
    def __init__(self):
        self._jobs: Dict[str, UploadJob] = {}
    
    def create_job(self, filename: str) -> str:
        job_id = str(uuid.uuid4())
        self._jobs[job_id] = UploadJob(job_id, filename)
        return job_id
    
    def get_job(self, job_id: str) -> Optional[UploadJob]:
        return self._jobs.get(job_id)
    
    def update_status(self, job_id: str, status: JobStatus, progress: int = None, error: str = None):
        job = self._jobs.get(job_id)
        if job:
            job.status = status
            if progress is not None:
                job.progress = progress
            if error is not None:
                job.error = error
    
    def complete_job(self, job_id: str, result: Dict):
        job = self._jobs.get(job_id)
        if job:
            job.status = JobStatus.COMPLETED
            job.progress = 100
            job.result = result

job_manager = JobManager()
