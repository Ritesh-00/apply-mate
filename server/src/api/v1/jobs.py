from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel

from src.api.dependencies import get_current_user_id
from src.db.repositories.job_repo import JobRepository, JobStatus
from src.schemas.job import JobSearchFilters, MatchedJobResponse
from src.services.job_service import discover_and_match_jobs, update_user_job_status

router = APIRouter(prefix="/jobs", tags=["jobs"])


class JobStatusUpdateRequest(BaseModel):
    status: JobStatus


@router.post("/discover", response_model=list[MatchedJobResponse])
def discover_jobs(
    user_id: str = Depends(get_current_user_id),
    filters: JobSearchFilters | None = None,
    max_results_per_role: int = Query(default=5, ge=1, le=10),
    auto_send_emails: bool = Query(default=False),
    auto_send_dry_run: bool = Query(default=False),
    min_match_score: float = Query(default=55.0, ge=0.0, le=100.0),
    max_auto_emails: int = Query(default=5, ge=1, le=10),
) -> list[MatchedJobResponse]:
    """Discover, deduplicate, semantically rank jobs, and optionally auto-send HR outreach."""
    return discover_and_match_jobs(
        user_id=user_id,
        filters=filters,
        max_results_per_role=max_results_per_role,
        auto_send_emails=auto_send_emails,
        auto_send_dry_run=auto_send_dry_run,
        min_match_score=min_match_score,
        max_auto_emails=max_auto_emails,
    )


@router.get("", response_model=list[MatchedJobResponse])
def list_tracked_jobs(
    user_id: str = Depends(get_current_user_id),
    status: JobStatus | None = Query(default=None),
) -> list[MatchedJobResponse]:
    """List jobs tracked for the authenticated user, optionally filtered by status."""
    docs = JobRepository().list_user_jobs(user_id=user_id, status=status)
    return [MatchedJobResponse.model_validate(doc) for doc in docs]


@router.patch("/{job_id}/status")
def patch_job_status(
    job_id: str,
    payload: JobStatusUpdateRequest,
    user_id: str = Depends(get_current_user_id),
) -> dict[str, str]:
    """Update the authenticated user's tracking status for a job."""
    update_user_job_status(user_id=user_id, job_id=job_id, status=payload.status)
    return {"status": "updated", "job_id": job_id, "new_status": payload.status}
