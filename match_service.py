from typing import List

from sqlalchemy.orm import Session

from app.db.repositories import JobRepository, ResumeRepository, MatchLogRepository
from app.models.schemas import MatchResponse, MatchScore
from app.utils import skills as skills_utils
from app.utils.vector_registry import get_resume_index, get_job_index


class MatchService:
    """Implements resume ↔ job matching with composite scoring."""

    def __init__(self, db: Session):
        self.db = db
        self.job_repo = JobRepository(db)
        self.resume_repo = ResumeRepository(db)
        self.match_log_repo = MatchLogRepository(db)
        self.resume_index = get_resume_index()
        self.job_index = get_job_index()

    def _experience_score(
        self, resume_years: float | None, required_years: float | None
    ) -> float:
        if resume_years is None or required_years is None:
            return 0.0
        if resume_years >= required_years:
            return 1.0
        return max(0.0, resume_years / (required_years + 1e-6))

    def match_for_job(self, job_id: int, top_k: int = 10) -> MatchResponse:
        job = self.job_repo.get(job_id)
        if not job:
            raise ValueError(f"Job {job_id} not found")

        # Semantic similarity: query resumes by job vector
        job_vec_results = self.job_index.search  # we store job vectors there
        # Get the job vector indirectly by querying with itself:
        # For demo, we simply search resumes using the job description.
        from app.services.embedding_service import get_embedding_service

        emb = get_embedding_service()
        job_vec = emb.embed_document(job.description)
        resume_index = self.resume_index
        semantic_matches = resume_index.search(job_vec, top_k)

        job_skills = job.skills.split(",") if job.skills else []

        matches: List[MatchScore] = []
        for resume_id, semantic_score in semantic_matches:
            resume = self.resume_repo.get(resume_id)
            if not resume:
                continue
            resume_skills = resume.skills.split(",") if resume.skills else []

            skill_overlap_score, matched_skills, missing_skills = (
                skills_utils.compute_skill_overlap(resume_skills, job_skills)
            )
            exp_score = self._experience_score(
                resume.years_experience, job.required_years_experience
            )

            # Simple weighted composite score
            composite = (
                0.6 * semantic_score + 0.25 * skill_overlap_score + 0.15 * exp_score
            )

            self.match_log_repo.log_match(
                job_id=job.id,
                resume_id=resume.id,
                semantic_score=semantic_score,
                skill_overlap_score=skill_overlap_score,
                experience_score=exp_score,
                composite_score=composite,
            )

            matches.append(
                MatchScore(
                    resume_id=resume.id,
                    semantic_score=semantic_score,
                    skill_overlap_score=skill_overlap_score,
                    experience_score=exp_score,
                    composite_score=composite,
                    skills_matched=matched_skills,
                    skills_missing=missing_skills,
                )
            )

        # Sort matches by composite score descending
        matches.sort(key=lambda m: m.composite_score, reverse=True)

        return MatchResponse(job_id=job.id, top_k=top_k, matches=matches)


