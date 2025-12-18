from typing import List

from sqlalchemy.orm import Session

from app.db.repositories import JobRepository, ResumeRepository
from app.models.schemas import ExplanationResponse
from app.utils import skills as skills_utils


class ExplanationService:
    """
    Generates human-readable explanations for a given resume–job pair.

    This implementation is LLM-ready (you can plug in OpenAI or a local model),
    but defaults to a deterministic, template-based explanation to keep the
    project runnable without external dependencies.
    """

    def __init__(self, db: Session):
        self.db = db
        self.job_repo = JobRepository(db)
        self.resume_repo = ResumeRepository(db)

    def explain(self, resume_id: int, job_id: int) -> ExplanationResponse:
        resume = self.resume_repo.get(resume_id)
        job = self.job_repo.get(job_id)
        if not resume or not job:
            raise ValueError("Resume or Job not found")

        resume_skills = resume.skills.split(",") if resume.skills else []
        job_skills = job.skills.split(",") if job.skills else []

        _, matched, missing = skills_utils.compute_skill_overlap(
            resume_skills, job_skills
        )

        strengths: List[str] = matched
        gaps: List[str] = missing

        explanation = (
            f"The candidate shows strong alignment with the '{job.title}' role"
            f" at {job.company or 'the company'}.\n\n"
            f"**Strengths:** The resume highlights skills such as {', '.join(strengths) if strengths else 'no explicit matches from the taxonomy'} "
            f"that are relevant to the job description.\n"
            f"**Gaps:** The job description emphasizes {', '.join(gaps) if gaps else 'no major missing skills based on the taxonomy'} "
            f"that are not clearly present in the resume.\n\n"
            f"Overall, the match is driven by semantic similarity between the candidate's experience and the job requirements "
            f"as well as the overlap in core technical skills."
        )

        return ExplanationResponse(
            resume_id=resume.id,
            job_id=job.id,
            explanation=explanation,
            strengths=strengths,
            gaps=gaps,
        )


