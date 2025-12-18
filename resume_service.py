from typing import Optional, List

from fastapi import UploadFile
from sqlalchemy.orm import Session

from app.db.repositories import ResumeRepository
from app.models.schemas import ResumeUploadResponse
from app.services.embedding_service import get_embedding_service
from app.utils import skills as skills_utils
from app.utils.parsers import extract_text_from_upload
from app.utils.vector_registry import get_resume_index


class ResumeService:
    """Handles resume ingestion, parsing, and embedding."""

    def __init__(self, db: Session):
        self.db = db
        self.repo = ResumeRepository(db)
        self.embedding_service = get_embedding_service()
        self.index = get_resume_index()

    async def ingest_resume(
        self,
        file: UploadFile,
        candidate_name: Optional[str],
        years_experience: Optional[float],
    ) -> ResumeUploadResponse:
        raw_text = await extract_text_from_upload(file)
        extracted_skills = skills_utils.extract_skills(raw_text)
        skills_str = ",".join(extracted_skills) if extracted_skills else None

        resume = self.repo.create(
            raw_text=raw_text,
            candidate_name=candidate_name,
            years_experience=years_experience,
            skills=skills_str,
        )

        # Embed and index
        vec = self.embedding_service.embed_document(raw_text)
        self.index.add([resume.id], vec)

        return ResumeUploadResponse(
            resume_id=resume.id,
            candidate_name=resume.candidate_name,
            years_experience=resume.years_experience,
            skills=extracted_skills,
        )

    def get_resume_skills(self, resume_id: int) -> List[str]:
        resume = self.repo.get(resume_id)
        if not resume or not resume.skills:
            return []
        return [s for s in resume.skills.split(",") if s]


