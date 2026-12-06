from pydantic import BaseModel, Field

from src.agent.nodes.job_finder import find_jobs_for_roles
from src.agent.nodes.resume_analyzer import analyze_resume
from src.core.logging import get_logger
from src.db.vector_store import upsert_resume_embedding
from src.schemas.job import JobPosting, JobSearchFilters
from src.schemas.resume import ResumeAnalysis

logger = get_logger(__name__)


class JobDiscoveryResult(BaseModel):
    """Output returned by the end-to-end resume-to-job discovery pipeline."""

    resume_id: str
    analysis: ResumeAnalysis
    jobs: list[JobPosting] = Field(default_factory=list)


def run_job_discovery_pipeline(
    resume_text: str,
    user_id: str,
    resume_id: str,
    filters: JobSearchFilters | None = None,
    max_results_per_role: int = 5,
) -> JobDiscoveryResult:
    """Analyze a resume, store its user-scoped embedding, and discover matching jobs."""
    logger.info("Starting job discovery pipeline user_id=%s resume_id=%s", user_id, resume_id)

    analysis = analyze_resume(resume_text)

    upsert_resume_embedding(
        user_id=user_id,
        resume_id=resume_id,
        text=resume_text,
        extra_metadata={"experience_level": analysis.experience_level},
    )

    jobs = find_jobs_for_roles(
        roles=analysis.top_5_roles,
        filters=filters,
        max_results_per_role=max_results_per_role,
    )

    logger.info(
        "Completed job discovery pipeline user_id=%s jobs_found=%d",
        user_id,
        len(jobs),
    )
    return JobDiscoveryResult(resume_id=resume_id, analysis=analysis, jobs=jobs)
