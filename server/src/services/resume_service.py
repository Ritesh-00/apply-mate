from src.agent.nodes.resume_analyzer import analyze_resume
from src.core.exceptions import DocumentParseError, NotFoundError
from src.core.logging import get_logger
from src.db.repositories.resume_repo import ResumeRepository
from src.db.vector_store import upsert_resume_embedding
from src.integrations.pdf_parser import extract_text_from_pdf_bytes
from src.schemas.resume import ResumeAnalysis, ResumeUploadResponse

logger = get_logger(__name__)


def process_and_store_resume(
    user_id: str,
    filename: str,
    file_bytes: bytes,
    resume_repo: ResumeRepository | None = None,
) -> ResumeUploadResponse:
    """Parse an uploaded PDF resume, analyze it with the LLM, and persist to Mongo + Chroma."""
    if not filename.lower().endswith(".pdf"):
        raise DocumentParseError("Only PDF resumes are supported right now.")

    raw_text = extract_text_from_pdf_bytes(file_bytes, filename=filename)
    analysis = analyze_resume(raw_text)

    repo = resume_repo or ResumeRepository()
    resume_id = repo.save_resume(
        user_id=user_id,
        filename=filename,
        raw_text=raw_text,
        analysis=analysis,
    )

    upsert_resume_embedding(
        user_id=user_id,
        resume_id=resume_id,
        text=raw_text,
        extra_metadata={"experience_level": analysis.experience_level},
    )

    logger.info("Processed resume_id=%s for user_id=%s", resume_id, user_id)
    return ResumeUploadResponse(
        resume_id=resume_id,
        user_id=user_id,
        filename=filename,
        analysis=analysis,
    )


def get_latest_resume_analysis(
    user_id: str,
    resume_repo: ResumeRepository | None = None,
) -> tuple[str, str, ResumeAnalysis]:
    """Return (resume_id, raw_text, ResumeAnalysis) for a user's most recent resume."""
    repo = resume_repo or ResumeRepository()
    doc = repo.get_latest_by_user(user_id)
    if not doc:
        raise NotFoundError(f"No resume found for user '{user_id}'. Please upload a resume first.")

    analysis = ResumeAnalysis.model_validate(doc["analysis"])
    return doc["id"], doc["raw_text"], analysis


def get_latest_resume_details(
    user_id: str,
    resume_repo: ResumeRepository | None = None,
) -> ResumeUploadResponse:
    """Return ResumeUploadResponse including filename and resume_id for UI hydration."""
    repo = resume_repo or ResumeRepository()
    doc = repo.get_latest_by_user(user_id)
    if not doc:
        raise NotFoundError(f"No resume found for user '{user_id}'. Please upload a resume first.")

    return ResumeUploadResponse(
        resume_id=doc["id"],
        user_id=doc["user_id"],
        filename=doc.get("filename", "resume.pdf"),
        analysis=ResumeAnalysis.model_validate(doc["analysis"]),
    )
