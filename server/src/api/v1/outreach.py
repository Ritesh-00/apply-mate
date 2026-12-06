from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from src.api.dependencies import get_current_user_id
from src.schemas.email import EmailDraft
from src.services.email_service import draft_job_outreach, send_job_outreach

router = APIRouter(prefix="/outreach", tags=["outreach"])


class OutreachDraftRequest(BaseModel):
    job_id: str = Field(..., min_length=1)
    candidate_name: str = Field(default="Candidate", min_length=1, max_length=100)


class OutreachSendRequest(BaseModel):
    draft: EmailDraft
    dry_run: bool = False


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
) -> dict[str, str]:
    """Send an approved outreach email and mark the job as emailed."""
    return send_job_outreach(
        user_id=user_id,
        draft=payload.draft,
        dry_run=payload.dry_run,
    )
