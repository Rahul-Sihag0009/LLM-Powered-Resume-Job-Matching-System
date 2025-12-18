from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.schemas import JobUploadRequest, JobUploadResponse
from app.services.job_service import JobService


router = APIRouter()


@router.post(
    "/upload_job",
    response_model=JobUploadResponse,
    summary="Create and index a job description",
)
def upload_job(
    payload: JobUploadRequest, db: Session = Depends(get_db)
) -> JobUploadResponse:
    """
    Ingest a job description, extract skills, generate embeddings, and
    store in metadata DB + FAISS.
    """
    service = JobService(db)
    return service.ingest_job(payload)


