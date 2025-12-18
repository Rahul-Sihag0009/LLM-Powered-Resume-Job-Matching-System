from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.schemas import ExplanationResponse, MatchResponse
from app.services.explanation_service import ExplanationService
from app.services.match_service import MatchService


router = APIRouter()


@router.get(
    "/match/{job_id}",
    response_model=MatchResponse,
    summary="Get top-K matching resumes for a given job",
)
def match_job(
    job_id: int,
    top_k: int = 10,
    db: Session = Depends(get_db),
) -> MatchResponse:
    try:
        service = MatchService(db)
        return service.match_for_job(job_id=job_id, top_k=top_k)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get(
    "/explain_match/{resume_id}/{job_id}",
    response_model=ExplanationResponse,
    summary="Explain why a resume matches a job",
)
def explain_match(
    resume_id: int,
    job_id: int,
    db: Session = Depends(get_db),
) -> ExplanationResponse:
    try:
        service = ExplanationService(db)
        return service.explain(resume_id=resume_id, job_id=job_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


