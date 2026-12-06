from functools import lru_cache
from typing import Any

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from src.core.logging import get_logger
from src.core.settings import get_settings

logger = get_logger(__name__)

RESUME_COLLECTION = "resume_embeddings"
JOB_COLLECTION = "job_embeddings"


@lru_cache(maxsize=1)
def get_embedding_model() -> GoogleGenerativeAIEmbeddings:
    """Return a cached Gemini embedding client configured from application settings."""
    settings = get_settings()
    return GoogleGenerativeAIEmbeddings(
        model=settings.GEMINI_EMBEDDING_MODEL,
        output_dimensionality=settings.EMBEDDING_DIM,
        google_api_key=settings.GOOGLE_API_KEY.get_secret_value(),
    )


@lru_cache(maxsize=4)
def get_vector_store(collection_name: str = RESUME_COLLECTION) -> Chroma:
    """Return a cached Chroma collection anchored to the configured persist directory."""
    settings = get_settings()
    settings.ensure_storage_dirs()

    logger.debug("Initializing Chroma collection '%s' at %s", collection_name, settings.CHROMA_PERSIST_DIR)
    return Chroma(
        collection_name=collection_name,
        embedding_function=get_embedding_model(),
        persist_directory=str(settings.CHROMA_PERSIST_DIR),
    )


def upsert_resume_embedding(
    user_id: str,
    resume_id: str,
    text: str,
    extra_metadata: dict[str, Any] | None = None,
) -> str:
    """Store or update a user's resume embedding with strict user_id metadata isolation."""
    metadata: dict[str, Any] = {
        "user_id": user_id,
        "resume_id": resume_id,
        **(extra_metadata or {}),
    }
    store = get_vector_store(RESUME_COLLECTION)
    # Deterministic ID prevents duplicate vectors when a resume is re-uploaded
    store.add_texts(texts=[text], metadatas=[metadata], ids=[resume_id])
    logger.info("Upserted resume embedding resume_id=%s user_id=%s", resume_id, user_id)
    return resume_id


def upsert_job_embedding(
    job_id: str,
    text: str,
    extra_metadata: dict[str, Any] | None = None,
) -> str:
    """Store or update a job description embedding for semantic resume-to-job matching."""
    metadata: dict[str, Any] = {
        "job_id": job_id,
        **(extra_metadata or {}),
    }
    store = get_vector_store(JOB_COLLECTION)
    store.add_texts(texts=[text], metadatas=[metadata], ids=[job_id])
    logger.debug("Upserted job embedding job_id=%s", job_id)
    return job_id


def search_matching_jobs(
    resume_text: str,
    k: int = 10,
    where: dict[str, Any] | None = None,
) -> list[tuple[Document, float]]:
    """Return top-k semantically similar jobs with their distance scores."""
    store = get_vector_store(JOB_COLLECTION)
    return store.similarity_search_with_score(query=resume_text, k=k, filter=where)
