from typing import List, Optional

from sqlalchemy.orm import Session

from app.db.repositories import JobRepository
from app.models.schemas import JobUploadRequest, JobUploadResponse
from app.services.embedding_service import get_embedding_service
from app.utils import skills as skills_utils
from app.utils.vector_registry import get_job_index


class JobService:
    """Handles job posting ingestion, parsing, and embedding."""

    def __init__(self, db: Session):
        self.db = db
        self.repo = JobRepository(db)
        self.embedding_service = get_embedding_service()
        self.index = get_job_index()

    def ingest_job(self, req: JobUploadRequest) -> JobUploadResponse:
        extracted_skills = skills_utils.extract_skills(req.description)
        skills_str = ",".join(extracted_skills) if extracted_skills else None

        job = self.repo.create(
            title=req.title,
            description=req.description,
            company=req.company,
            required_years_experience=req.required_years_experience,
            skills=skills_str,
        )

        vec = self.embedding_service.embed_document(job.description)
        self.index.add([job.id], vec)

        return JobUploadResponse(
            job_id=job.id,
            title=job.title,
            company=job.company,
            required_years_experience=job.required_years_experience,
            skills=extracted_skills,
        )

    def get_job_skills(self, job_id: int) -> List[str]:
        job = self.repo.get(job_id)
        if not job or not job.skills:
            return []
        return [s for s in job.skills.split(",") if s]


