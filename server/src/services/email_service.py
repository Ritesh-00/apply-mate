from src.agent.nodes.email_drafter import draft_outreach_email
from src.core.exceptions import ApplyMateError, ConfigurationError, NotFoundError
from src.core.logging import get_logger
from src.db.repositories.job_repo import JobRepository
from src.db.repositories.resume_repo import ResumeRepository
from src.db.repositories.user_repo import UserRepository
from src.integrations.email_sender import send_email
from src.schemas.email import EmailDraft
from src.schemas.job import JobPosting, MatchedJobResponse
from src.schemas.resume import ResumeAnalysis
from src.services.resume_service import get_latest_resume_analysis, get_latest_resume_file

logger = get_logger(__name__)


def _resolve_candidate_name(user_id: str, fallback: str = "Candidate") -> str:
    try:
        user_doc = UserRepository().get_by_id(user_id)
        if user_doc and user_doc.get("full_name"):
            return str(user_doc["full_name"])
    except Exception:
        pass
    return fallback


def draft_job_outreach(
    user_id: str,
    job_id: str,
    candidate_name: str = "Candidate",
    job_repo: JobRepository | None = None,
) -> EmailDraft:
    """Draft a personalized outreach email for a stored job that has an HR email."""
    repo = job_repo or JobRepository()
    job_doc = repo.get_job_by_id(job_id)
    if not job_doc:
        raise NotFoundError(f"Job '{job_id}' not found.")

    job = JobPosting.model_validate(job_doc)
    if not job.hr_email:
        raise ApplyMateError(f"Job '{job.job_title}' at '{job.company_name}' has no hiring team email.")

    _resume_id, _raw_text, analysis = get_latest_resume_analysis(user_id=user_id)
    return draft_outreach_email(
        job_id=job_id,
        job=job,
        resume_analysis=analysis,
        candidate_name=candidate_name,
    )


def send_job_outreach(
    user_id: str,
    draft: EmailDraft,
    dry_run: bool = False,
    attach_resume: bool = True,
    job_repo: JobRepository | None = None,
    resume_repo: ResumeRepository | None = None,
) -> dict[str, str | None]:
    """Send an outreach email (with the user's latest PDF resume attached) and mark job emailed."""
    attachment_filename: str | None = None
    attachment_bytes: bytes | None = None

    if attach_resume:
        resume_file = get_latest_resume_file(user_id=user_id, resume_repo=resume_repo)
        if resume_file:
            attachment_filename, attachment_bytes = resume_file
        else:
            logger.warning("No stored PDF file found to attach for user_id=%s", user_id)

    if not dry_run:
        send_email(
            to_email=str(draft.recipient_email),
            subject=draft.subject,
            body=draft.body,
            attachment_bytes=attachment_bytes,
            attachment_filename=attachment_filename,
        )

    repo = job_repo or JobRepository()
    updated = repo.update_user_job_status(user_id=user_id, job_id=draft.job_id, status="emailed")
    if not updated:
        repo.link_user_job(user_id=user_id, job_id=draft.job_id, status="emailed")

    mode = "dry_run" if dry_run else "sent"
    logger.info(
        "Outreach email %s for user_id=%s job_id=%s attachment=%s",
        mode,
        user_id,
        draft.job_id,
        attachment_filename or "none",
    )
    return {
        "status": mode,
        "job_id": draft.job_id,
        "recipient": str(draft.recipient_email),
        "attachment": attachment_filename,
    }


def auto_send_outreach_for_jobs(
    user_id: str,
    jobs: list[MatchedJobResponse],
    analysis: ResumeAnalysis,
    candidate_name: str | None = None,
    min_match_score: float = 55.0,
    max_emails: int = 5,
    dry_run: bool = False,
    attach_resume: bool = True,
    job_repo: JobRepository | None = None,
    resume_repo: ResumeRepository | None = None,
) -> list[MatchedJobResponse]:
    """Automatically draft and send JD-tailored emails (with resume PDF) for qualifying jobs."""
    repo = job_repo or JobRepository()
    resolved_name = candidate_name or _resolve_candidate_name(user_id)
    sent_count = 0
    updated_jobs: list[MatchedJobResponse] = []

    for job in jobs:
        should_email = (
            sent_count < max_emails
            and job.hr_email is not None
            and job.status in ("new", "saved")
            and job.match_score >= min_match_score
        )
        if not should_email:
            updated_jobs.append(job)
            continue

        try:
            draft = draft_outreach_email(
                job_id=job.job_id,
                job=JobPosting.model_validate(job.model_dump()),
                resume_analysis=analysis,
                candidate_name=resolved_name,
            )
            send_job_outreach(
                user_id=user_id,
                draft=draft,
                dry_run=dry_run,
                attach_resume=attach_resume,
                job_repo=repo,
                resume_repo=resume_repo,
            )
            sent_count += 1
            updated_jobs.append(job.model_copy(update={"status": "emailed"}))
        except ConfigurationError:
            raise
        except Exception as exc:
            logger.warning("Auto-outreach skipped for job_id=%s (%s)", job.job_id, exc)
            updated_jobs.append(job)

    logger.info("Auto-outreach processed %d email(s) (dry_run=%s) for user_id=%s", sent_count, dry_run, user_id)
    return updated_jobs
