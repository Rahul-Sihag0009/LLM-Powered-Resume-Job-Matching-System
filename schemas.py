from typing import List, Optional

from pydantic import BaseModel, Field


class ResumeUploadResponse(BaseModel):
    resume_id: int
    candidate_name: Optional[str]
    years_experience: Optional[float]
    skills: List[str] = Field(default_factory=list)


class JobUploadRequest(BaseModel):
    title: str
    description: str
    company: Optional[str] = None
    required_years_experience: Optional[float] = None


class JobUploadResponse(BaseModel):
    job_id: int
    title: str
    company: Optional[str]
    required_years_experience: Optional[float]
    skills: List[str] = Field(default_factory=list)


class MatchScore(BaseModel):
    resume_id: int
    semantic_score: float
    skill_overlap_score: float
    experience_score: float
    composite_score: float
    skills_matched: List[str] = Field(default_factory=list)
    skills_missing: List[str] = Field(default_factory=list)


class MatchResponse(BaseModel):
    job_id: int
    top_k: int
    matches: List[MatchScore]


class ExplanationResponse(BaseModel):
    resume_id: int
    job_id: int
    explanation: str
    strengths: List[str] = Field(default_factory=list)
    gaps: List[str] = Field(default_factory=list)


