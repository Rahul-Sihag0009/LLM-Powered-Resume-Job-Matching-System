from typing import Iterable, List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import models


class ResumeRepository:
    """Data access layer for resumes and associated embeddings."""

    def __init__(self, db: Session):
        self.db = db

    def create(
        self,
        raw_text: str,
        candidate_name: Optional[str],
        years_experience: Optional[float],
        skills: Optional[str],
    ) -> models.Resume:
        resume = models.Resume(
            raw_text=raw_text,
            candidate_name=candidate_name,
            years_experience=years_experience,
            skills=skills,
        )
        self.db.add(resume)
        self.db.commit()
        self.db.refresh(resume)
        return resume

    def get(self, resume_id: int) -> Optional[models.Resume]:
        return self.db.get(models.Resume, resume_id)

    def list_all(self) -> List[models.Resume]:
        return list(self.db.scalars(select(models.Resume)))


class JobRepository:
    """Data access layer for jobs and associated embeddings."""

    def __init__(self, db: Session):
        self.db = db

    def create(
        self,
        title: str,
        description: str,
        company: Optional[str],
        required_years_experience: Optional[float],
        skills: Optional[str],
    ) -> models.Job:
        job = models.Job(
            title=title,
            company=company,
            description=description,
            required_years_experience=required_years_experience,
            skills=skills,
        )
        self.db.add(job)
        self.db.commit()
        self.db.refresh(job)
        return job

    def get(self, job_id: int) -> Optional[models.Job]:
        return self.db.get(models.Job, job_id)

    def list_all(self) -> List[models.Job]:
        return list(self.db.scalars(select(models.Job)))


class MatchLogRepository:
    """Persistence for match scores for auditability and analysis."""

    def __init__(self, db: Session):
        self.db = db

    def log_match(
        self,
        job_id: int,
        resume_id: int,
        semantic_score: float,
        skill_overlap_score: float,
        experience_score: float,
        composite_score: float,
    ) -> models.MatchLog:
        log = models.MatchLog(
            job_id=job_id,
            resume_id=resume_id,
            semantic_score=semantic_score,
            skill_overlap_score=skill_overlap_score,
            experience_score=experience_score,
            composite_score=composite_score,
        )
        self.db.add(log)
        self.db.commit()
        self.db.refresh(log)
        return log


