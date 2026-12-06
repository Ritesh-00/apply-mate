from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from src.api.dependencies import get_current_user_id
from src.db.repositories.job_repo import JobRepository
from src.schemas.email import EmailDraft
from src.schemas.job import MatchedJobResponse
from src.services.email_service import (
    auto_send_outreach_for_jobs,
    draft_job_outreach,
    send_job_outreach,
)
from src.services.resume_service import get_latest_resume_analysis

router = APIRouter(prefix="/outreach", tags=["outreach"])


class OutreachDraftRequest(BaseModel):
    job_id: str = Field(..., min_length=1)
    candidate_name: str = Field(default="Candidate", min_length=1, max_length=100)


class OutreachSendRequest(BaseModel):
    draft: EmailDraft
    dry_run: bool = False
    attach_resume: bool = True


class AutoOutreachRequest(BaseModel):
    min_match_score: float = Field(default=55.0, ge=0.0, le=100.0)
    max_emails: int = Field(default=5, ge=1, le=10)
    dry_run: bool = False
    attach_resume: bool = True


@router.post("/draft", response_model=EmailDraft)
def create_outreach_draft(
    payload: OutreachDraftRequest,
    user_id: str = Depends(get_current_user_id),
) -> EmailDraft:
    """Generate a personalized cold outreach draft for user review before sending."""
    return draft_job_outreach(
        user_id=user_id,
        job_id=payload.job_id,
        candidate_name=payload.candidate_name,
    )


@router.post("/send")
def send_outreach(
    payload: OutreachSendRequest,
    user_id: str = Depends(get_current_user_id),
) -> dict[str, str | None]:
    """Send an approved outreach email and mark the job as emailed."""
    return send_job_outreach(
        user_id=user_id,
        draft=payload.draft,
        dry_run=payload.dry_run,
        attach_resume=payload.attach_resume,
    )


@router.post("/auto-send", response_model=list[MatchedJobResponse])
def auto_send_outreach(
    payload: AutoOutreachRequest,
    user_id: str = Depends(get_current_user_id),
) -> list[MatchedJobResponse]:
    """Automatically draft and send JD-tailored emails to tracked jobs with HR contacts."""
    repo = JobRepository()
    tracked_docs = repo.list_user_jobs(user_id=user_id)
    jobs = [MatchedJobResponse.model_validate(doc) for doc in tracked_docs]
    if not jobs:
        return []

    _resume_id, _raw_text, analysis = get_latest_resume_analysis(user_id=user_id)
    return auto_send_outreach_for_jobs(
        user_id=user_id,
        jobs=jobs,
        analysis=analysis,
        min_match_score=payload.min_match_score,
        max_emails=payload.max_emails,
        dry_run=payload.dry_run,
        attach_resume=payload.attach_resume,
        job_repo=repo,
    )
