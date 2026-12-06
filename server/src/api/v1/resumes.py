from fastapi import APIRouter, Depends, File, UploadFile

from src.api.dependencies import get_current_user_id
from src.schemas.resume import ResumeAnalysis, ResumeUploadResponse
from src.services.resume_service import get_latest_resume_details, process_and_store_resume

router = APIRouter(prefix="/resumes", tags=["resumes"])


@router.post("/upload", response_model=ResumeUploadResponse)
async def upload_resume(
    user_id: str = Depends(get_current_user_id),
    file: UploadFile = File(...),
) -> ResumeUploadResponse:
    """Upload a PDF resume, extract insights, and store embeddings."""
    file_bytes = await file.read()
    return process_and_store_resume(
        user_id=user_id,
        filename=file.filename or "resume.pdf",
        file_bytes=file_bytes,
    )


@router.get("/latest", response_model=ResumeUploadResponse)
def get_latest_resume(
    user_id: str = Depends(get_current_user_id),
) -> ResumeUploadResponse:
    """Return the latest parsed resume and metadata for the authenticated user."""
    return get_latest_resume_details(user_id=user_id)
