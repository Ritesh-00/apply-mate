from typing import Literal

from pydantic import BaseModel, Field


class ResumeAnalysis(BaseModel):
    """Structured insights extracted from a user's resume by the LLM."""

    top_5_roles: list[str] = Field(
        ...,
        min_length=3,
        max_length=5,
        description="Top 3-5 most relevant job titles/roles for this candidate.",
    )
    skills: list[str] = Field(
        default_factory=list,
        description="Key technical and domain skills found in the resume.",
    )
    experience_level: Literal["intern", "junior", "mid", "senior"] = Field(
        ...,
        description="Estimated career level based on experience and projects.",
    )
    summary: str = Field(
        ...,
        description="Concise 2-3 sentence professional summary of the candidate.",
    )
    improvements: list[str] = Field(
        default_factory=list,
        description="Actionable suggestions to improve the resume (ATS keywords, metrics, clarity).",
    )


class ResumeUploadResponse(BaseModel):
    """API response returned after uploading and analyzing a resume."""

    resume_id: str
    user_id: str
    filename: str
    analysis: ResumeAnalysis
