from typing import Literal

from pydantic import BaseModel, EmailStr, Field

JobWorkMode = Literal["remote", "hybrid", "onsite", "unknown"]
JobEmploymentType = Literal["job", "internship", "unknown"]


class JobSearchFilters(BaseModel):
    """User preferences used to filter job discovery."""

    employment_type: Literal["job", "internship", "both"] = "both"
    work_mode: Literal["remote", "hybrid", "onsite", "any"] = "any"
    location: str | None = None
    min_salary: int | None = Field(default=None, ge=0)
    max_salary: int | None = Field(default=None, ge=0)


class JobPosting(BaseModel):
    """Structured representation of a single discovered job posting."""

    job_title: str
    company_name: str
    location: str = "Not specified"
    work_mode: JobWorkMode = "unknown"
    employment_type: JobEmploymentType = "unknown"
    salary_range: str | None = None
    description: str
    apply_link: str
    hr_email: EmailStr | None = None
    source_platform: str = "web"


class JobPostingList(BaseModel):
    """Wrapper schema for structured LLM extraction of multiple job postings."""

    jobs: list[JobPosting] = Field(default_factory=list)


class MatchedJobResponse(JobPosting):
    """Job posting enriched with semantic match score and user tracking status."""

    job_id: str
    match_score: float = Field(..., ge=0.0, le=100.0)
    matched_skills: list[str] = Field(default_factory=list)
    missing_skills: list[str] = Field(default_factory=list)
    status: Literal["new", "saved", "applied", "emailed", "dismissed"] = "new"
