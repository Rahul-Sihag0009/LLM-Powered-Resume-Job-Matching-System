from typing import Optional

from fastapi import APIRouter, Depends, File, Form, UploadFile
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.schemas import ResumeUploadResponse
from app.services.resume_service import ResumeService


router = APIRouter()


@router.post(
    "/upload_resume",
    response_model=ResumeUploadResponse,
    summary="Upload and index a resume",
)
async def upload_resume(
    file: UploadFile = File(...),
    candidate_name: Optional[str] = Form(default=None),
    years_experience: Optional[float] = Form(default=None),
    db: Session = Depends(get_db),
) -> ResumeUploadResponse:
    """
    Accepts a resume file (PDF/DOCX/TXT), extracts text and skills, generates
    embeddings, and stores metadata + vectors.
    """
    service = ResumeService(db)
    return await service.ingest_resume(
        file=file, candidate_name=candidate_name, years_experience=years_experience
    )


