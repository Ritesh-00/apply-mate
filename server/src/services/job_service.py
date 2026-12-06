from src.agent.nodes.job_finder import find_jobs_for_roles
from src.core.exceptions import NotFoundError
from src.core.logging import get_logger
from src.db.repositories.job_repo import JobRepository, JobStatus
from src.db.vector_store import search_matching_jobs, upsert_job_embedding
from src.schemas.job import JobPosting, JobSearchFilters, MatchedJobResponse
from src.services.email_service import auto_send_outreach_for_jobs
from src.services.resume_service import get_latest_resume_analysis

logger = get_logger(__name__)


def _compute_skill_overlap(candidate_skills: list[str], job_text: str) -> tuple[list[str], list[str]]:
    """Identify which candidate skills appear in the job description."""
    lowered = job_text.lower()
    matched = [skill for skill in candidate_skills if skill.lower() in lowered]
    missing = [skill for skill in candidate_skills if skill.lower() not in lowered]
    return matched, missing


def _distance_to_score(distance: float) -> float:
    """Convert Chroma L2/cosine distance into a bounded 0-100 match percentage."""
    similarity = max(0.0, 1.0 - (distance / 2.0))
    return round(min(100.0, similarity * 100.0), 1)


def discover_and_match_jobs(
    user_id: str,
    filters: JobSearchFilters | None = None,
    max_results_per_role: int = 5,
    auto_send_emails: bool = False,
    auto_send_dry_run: bool = False,
    min_match_score: float = 55.0,
    max_auto_emails: int = 5,
    job_repo: JobRepository | None = None,
) -> list[MatchedJobResponse]:
    """Discover jobs for a user's resume, deduplicate in Mongo, rank via Chroma, and optionally auto-email HR."""
    _resume_id, resume_text, analysis = get_latest_resume_analysis(user_id=user_id)

    discovered = find_jobs_for_roles(
        roles=analysis.top_5_roles,
        filters=filters,
        max_results_per_role=max_results_per_role,
    )
    if not discovered:
        return []

    repo = job_repo or JobRepository()
    stored_pairs: list[tuple[str, JobPosting]] = repo.upsert_jobs(discovered)

    job_lookup: dict[str, JobPosting] = {}
    for job_id, job in stored_pairs:
        job_lookup[job_id] = job
        embed_text = f"{job.job_title} at {job.company_name}\n{job.description}"
        upsert_job_embedding(
            job_id=job_id,
            text=embed_text,
            extra_metadata={"company_name": job.company_name, "work_mode": job.work_mode},
        )

    semantic_hits = search_matching_jobs(resume_text=resume_text, k=len(stored_pairs))
    score_by_id: dict[str, float] = {}
    for doc, distance in semantic_hits:
        jid = doc.metadata.get("job_id")
        if jid and jid in job_lookup:
            score_by_id[jid] = _distance_to_score(distance)

    results: list[MatchedJobResponse] = []
    for job_id, job in stored_pairs:
        match_score = score_by_id.get(job_id, 50.0)
        matched_skills, missing_skills = _compute_skill_overlap(analysis.skills, job.description)
        persisted_status = repo.link_user_job(
            user_id=user_id,
            job_id=job_id,
            match_score=match_score,
            status="new",
            matched_skills=matched_skills,
            missing_skills=missing_skills[:5],
        )

        results.append(
            MatchedJobResponse(
                **job.model_dump(),
                job_id=job_id,
                match_score=match_score,
                matched_skills=matched_skills,
                missing_skills=missing_skills[:5],
                status=persisted_status,
            )
        )

    results.sort(key=lambda item: item.match_score, reverse=True)

    if auto_send_emails:
        results = auto_send_outreach_for_jobs(
            user_id=user_id,
            jobs=results,
            analysis=analysis,
            min_match_score=min_match_score,
            max_emails=max_auto_emails,
            dry_run=auto_send_dry_run,
            job_repo=repo,
        )

    logger.info("Discovered and ranked %d jobs for user_id=%s", len(results), user_id)
    return results


def update_user_job_status(
    user_id: str,
    job_id: str,
    status: JobStatus,
    job_repo: JobRepository | None = None,
) -> None:
    """Update a user's tracking status for a job, raising NotFoundError if unlinked."""
    repo = job_repo or JobRepository()
    updated = repo.update_user_job_status(user_id=user_id, job_id=job_id, status=status)
    if not updated:
        raise NotFoundError(f"Job '{job_id}' not found for user '{user_id}'.")
