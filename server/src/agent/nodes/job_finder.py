from src.agent.llm import get_llm
from src.agent.prompts.job_match import JOB_EXTRACTION_PROMPT
from src.core.exceptions import ExternalServiceError
from src.core.logging import get_logger
from src.integrations.tavily_client import search_jobs_raw
from src.schemas.job import JobPosting, JobPostingList, JobSearchFilters
from src.utils.url_utils import compute_job_hash

logger = get_logger(__name__)


def find_jobs_for_roles(
    roles: list[str],
    filters: JobSearchFilters | None = None,
    max_results_per_role: int = 5,
) -> list[JobPosting]:
    """Search and extract deduplicated structured job postings across target roles."""
    if not roles:
        return []

    structured_llm = get_llm().with_structured_output(JobPostingList)
    chain = JOB_EXTRACTION_PROMPT | structured_llm

    deduped: dict[str, JobPosting] = {}

    for role in roles:
        raw_results = search_jobs_raw(role=role, filters=filters, max_results=max_results_per_role)
        try:
            extracted: JobPostingList = chain.invoke({"role": role, "raw_results": raw_results})
        except Exception as exc:
            logger.exception("Job extraction LLM call failed for role='%s'", role)
            raise ExternalServiceError(f"Failed to extract jobs for role '{role}'.", detail=str(exc)) from exc

        for job in extracted.jobs:
            job_hash = compute_job_hash(job.apply_link, job.company_name, job.job_title)
            if job_hash not in deduped:
                deduped[job_hash] = job

    logger.info("Found %d unique job postings across %d role(s)", len(deduped), len(roles))
    return list(deduped.values())
