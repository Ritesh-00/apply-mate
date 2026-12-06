from functools import lru_cache
from typing import Any

from langchain_tavily import TavilySearch

from src.core.exceptions import ExternalServiceError
from src.core.logging import get_logger
from src.core.settings import get_settings
from src.schemas.job import JobSearchFilters

logger = get_logger(__name__)


@lru_cache(maxsize=4)
def get_tavily_client(max_results: int = 5) -> TavilySearch:
    """Return a cached TavilySearch client configured from application settings."""
    settings = get_settings()
    return TavilySearch(
        max_results=max_results,
        search_depth="advanced",
        tavily_api_key=settings.TAVILY_API_KEY.get_secret_value(),
    )


def build_job_search_query(role: str, filters: JobSearchFilters | None = None) -> str:
    """Build a keyword-focused web search query (not an LLM prompt) for a single role."""
    parts = [f'"{role.strip()}"']

    if filters:
        if filters.employment_type == "internship":
            parts.append("internship")
        elif filters.employment_type == "job":
            parts.append("hiring OR job")
        else:
            parts.append("(job OR internship)")

        if filters.work_mode != "any":
            parts.append(filters.work_mode)

        if filters.location:
            parts.append(filters.location.strip())

    parts.append("apply")
    return " ".join(parts)


def search_jobs_raw(role: str, filters: JobSearchFilters | None = None, max_results: int = 5) -> dict[str, Any]:
    """Execute a Tavily search for a single role and return raw search results."""
    query = build_job_search_query(role=role, filters=filters)
    logger.info("Searching jobs via Tavily: query=%s", query)

    try:
        client = get_tavily_client(max_results=max_results)
        return client.invoke({"query": query})
    except Exception as exc:
        logger.exception("Tavily search failed for role='%s'", role)
        raise ExternalServiceError(f"Job search failed for role '{role}'.", detail=str(exc)) from exc
