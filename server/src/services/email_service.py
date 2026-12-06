from src.agent.nodes.email_drafter import draft_outreach_email
from src.core.exceptions import ApplyMateError, NotFoundError
from src.core.logging import get_logger
from src.db.repositories.job_repo import JobRepository
from src.integrations.email_sender import send_email
from src.schemas.email import EmailDraft
from src.schemas.job import JobPosting
from src.services.resume_service import get_latest_resume_analysis

logger = get_logger(__name__)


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
    job_repo: JobRepository | None = None,
) -> dict[str, str]:
    """Send an approved outreach email (or simulate in dry_run) and mark the job as emailed."""
    if not dry_run:
        send_email(
            to_email=str(draft.recipient_email),
            subject=draft.subject,
            body=draft.body,
        )

    repo = job_repo or JobRepository()
    updated = repo.update_user_job_status(user_id=user_id, job_id=draft.job_id, status="emailed")
    if not updated:
        repo.link_user_job(user_id=user_id, job_id=draft.job_id, status="emailed")

    mode = "dry_run" if dry_run else "sent"
    logger.info("Outreach email %s for user_id=%s job_id=%s", mode, user_id, draft.job_id)
    return {
        "status": mode,
        "job_id": draft.job_id,
        "recipient": str(draft.recipient_email),
    }
