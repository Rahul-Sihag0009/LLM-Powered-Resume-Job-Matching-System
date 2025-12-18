from datetime import date
from typing import List, Optional

from sqlalchemy import ForeignKey, Integer, String, Text, Float, Date
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Resume(Base):
    __tablename__ = "resumes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    candidate_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    raw_text: Mapped[str] = mapped_column(Text, nullable=False)
    years_experience: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    skills: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # comma-separated

    embedding: Mapped["ResumeEmbedding"] = relationship(
        back_populates="resume", uselist=False, cascade="all, delete-orphan"
    )


class Job(Base):
    __tablename__ = "jobs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    company: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    required_years_experience: Mapped[Optional[float]] = mapped_column(
        Float, nullable=True
    )
    skills: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # comma-separated

    embedding: Mapped["JobEmbedding"] = relationship(
        back_populates="job", uselist=False, cascade="all, delete-orphan"
    )


class ResumeEmbedding(Base):
    __tablename__ = "resume_embeddings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    resume_id: Mapped[int] = mapped_column(
        ForeignKey("resumes.id", ondelete="CASCADE"), unique=True, index=True
    )
    vector: Mapped[bytes] = mapped_column(
        String, nullable=False
    )  # store as serialized (e.g., base64/np.tobytes); FAISS is primary store
    embedding_model: Mapped[str] = mapped_column(String(255), nullable=False)
    embedding_version: Mapped[str] = mapped_column(String(64), nullable=False)

    resume: Mapped[Resume] = relationship(back_populates="embedding")


class JobEmbedding(Base):
    __tablename__ = "job_embeddings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    job_id: Mapped[int] = mapped_column(
        ForeignKey("jobs.id", ondelete="CASCADE"), unique=True, index=True
    )
    vector: Mapped[bytes] = mapped_column(String, nullable=False)
    embedding_model: Mapped[str] = mapped_column(String(255), nullable=False)
    embedding_version: Mapped[str] = mapped_column(String(64), nullable=False)

    job: Mapped[Job] = relationship(back_populates="embedding")


class MatchLog(Base):
    __tablename__ = "match_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    job_id: Mapped[int] = mapped_column(ForeignKey("jobs.id", ondelete="CASCADE"))
    resume_id: Mapped[int] = mapped_column(ForeignKey("resumes.id", ondelete="CASCADE"))

    semantic_score: Mapped[float] = mapped_column(Float, nullable=False)
    skill_overlap_score: Mapped[float] = mapped_column(Float, nullable=False)
    experience_score: Mapped[float] = mapped_column(Float, nullable=False)
    composite_score: Mapped[float] = mapped_column(Float, nullable=False)


