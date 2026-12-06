from src.agent.llm import get_llm
from src.agent.prompts.job_match import JOB_EXTRACTION_PROMPT
from src.core.exceptions import ExternalServiceError
from src.core.logging import get_logger
from src.integrations.job_fetcher import fetch_jobs_multi_source
from src.integrations.tavily_client import search_jobs_raw
from src.schemas.job import JobPosting, JobPostingList, JobSearchFilters
from src.utils.email_extractor import extract_best_hr_email, scrape_hr_email_from_url
from src.utils.url_utils import compute_job_hash

logger = get_logger(__name__)


def _enrich_hr_email(job: JobPosting) -> JobPosting:
    """Populate hr_email from description or posting page when not already present."""
    if job.hr_email:
        return job
    candidate = extract_best_hr_email(job.description) or scrape_hr_email_from_url(job.apply_link)
    if candidate:
        try:
            return job.model_copy(update={"hr_email": candidate})
        except Exception:
            return job
    return job


def find_jobs_for_roles(
    roles: list[str],
    filters: JobSearchFilters | None = None,
    max_results_per_role: int = 5,
) -> list[JobPosting]:
    """Fetch structured jobs across free boards, fall back to Tavily if empty, and deduplicate."""
    if not roles:
        return []

    deduped: dict[str, JobPosting] = {}

    for role in roles:
        role_jobs = fetch_jobs_multi_source(
            role=role,
            filters=filters,
            max_results=max_results_per_role,
        )

        # Fallback to Tavily + LLM extraction only if structured boards yielded no results
        if not role_jobs:
            try:
                raw_results = search_jobs_raw(
                    role=role,
                    filters=filters,
                    max_results=max_results_per_role,
                )
                structured_llm = get_llm().with_structured_output(JobPostingList)
                extracted: JobPostingList = (JOB_EXTRACTION_PROMPT | structured_llm).invoke(
                    {"role": role, "raw_results": raw_results}
                )
                role_jobs = [_enrich_hr_email(j) for j in extracted.jobs]
            except ExternalServiceError:
                raise
            except Exception as exc:
                logger.warning("Tavily fallback extraction failed for role='%s': %s", role, exc)
                role_jobs = []

        for job in role_jobs:
            if filters and filters.work_mode != "any" and job.work_mode not in (filters.work_mode, "unknown"):
                continue
            job_hash = compute_job_hash(job.apply_link, job.company_name, job.job_title)
            if job_hash not in deduped:
                deduped[job_hash] = job

    logger.info("Found %d unique job postings across %d role(s)", len(deduped), len(roles))
    return list(deduped.values())
