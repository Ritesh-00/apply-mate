import hashlib
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

_TRACKING_PARAMS = frozenset(
    {
        "utm_source",
        "utm_medium",
        "utm_campaign",
        "utm_term",
        "utm_content",
        "ref",
        "source",
        "gh_src",
        "lever-source",
        "fbclid",
        "gclid",
        "trk",
    }
)


def normalize_job_url(url: str) -> str:
    """Normalize a job URL by stripping tracking params and trailing slashes."""
    cleaned = url.strip()
    if not cleaned:
        return ""

    parsed = urlparse(cleaned)
    scheme = (parsed.scheme or "https").lower()
    netloc = parsed.netloc.lower()
    path = parsed.path.rstrip("/") or "/"

    # Keep only meaningful query parameters (e.g., ?jobId=123), drop tracking noise
    filtered_params = [
        (k, v)
        for k, v in parse_qsl(parsed.query, keep_blank_values=False)
        if k.lower() not in _TRACKING_PARAMS and not k.lower().startswith("utm_")
    ]
    filtered_params.sort()
    query = urlencode(filtered_params)

    return urlunparse((scheme, netloc, path, "", query, ""))


def compute_job_hash(apply_link: str, company_name: str = "", job_title: str = "") -> str:
    """Compute a deterministic SHA-256 deduplication key for a job posting."""
    normalized = normalize_job_url(apply_link)
    key = normalized if normalized else f"{company_name.strip().lower()}::{job_title.strip().lower()}"
    return hashlib.sha256(key.encode("utf-8")).hexdigest()
