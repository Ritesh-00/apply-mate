import re
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup

from src.core.logging import get_logger

logger = get_logger(__name__)

_EMAIL_REGEX = re.compile(r"\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b")

_IGNORED_LOCAL_PREFIXES = (
    "noreply",
    "no-reply",
    "donotreply",
    "do-not-reply",
    "privacy",
    "legal",
    "dmca",
    "abuse",
    "security",
    "compliance",
    "billing",
    "accessibility",
    "unsubscribe",
    "mailer-daemon",
    "postmaster",
    "webmaster",
)

_IGNORED_DOMAINS = (
    "example.com",
    "example.org",
    "sentry.io",
    "wixpress.com",
    "schema.org",
    "w3.org",
    "googleapis.com",
    "cloudflare.com",
)

_PRIORITY_PREFIXES = (
    "hr",
    "talent",
    "recruit",
    "recruiting",
    "recruitment",
    "hiring",
    "career",
    "careers",
    "jobs",
    "job",
    "people",
    "apply",
    "founder",
    "cto",
)

_SKIP_SCRAPE_HOSTS = ("linkedin.com", "indeed.com", "glassdoor.com", "naukri.com", "ziprecruiter.com")


def _is_valid_hiring_email(email: str) -> bool:
    cleaned = email.strip().lower().rstrip(".")
    if "@" not in cleaned or len(cleaned) > 120:
        return False
    local, domain = cleaned.split("@", 1)
    if any(local.startswith(prefix) for prefix in _IGNORED_LOCAL_PREFIXES):
        return False
    if any(domain == bad or domain.endswith(f".{bad}") for bad in _IGNORED_DOMAINS):
        return False
    # Reject image/asset filenames matched like icon@2x.png
    if domain.endswith((".png", ".jpg", ".jpeg", ".svg", ".webp", ".gif", ".css", ".js")):
        return False
    return True


def _email_priority(email: str) -> tuple[int, int]:
    local = email.split("@", 1)[0].lower()
    for idx, prefix in enumerate(_PRIORITY_PREFIXES):
        if prefix in local:
            return (0, idx)
    if local in ("info", "contact", "hello", "team"):
        return (2, 0)
    return (1, 0)


def extract_best_hr_email(text: str | None) -> str | None:
    """Extract the most likely hiring/recruiter email from text, filtering junk addresses."""
    if not text:
        return None
    matches = _EMAIL_REGEX.findall(text)
    valid = []
    seen = set()
    for raw in matches:
        normalized = raw.strip().lower().rstrip(".")
        if normalized not in seen and _is_valid_hiring_email(normalized):
            seen.add(normalized)
            valid.append(normalized)
    if not valid:
        return None
    valid.sort(key=_email_priority)
    return valid[0]


def scrape_hr_email_from_url(url: str, timeout: float = 5.0) -> str | None:
    """Attempt to extract a mailto or visible HR email directly from a job posting page."""
    if not url:
        return None
    host = (urlparse(url).hostname or "").lower()
    if any(skip in host for skip in _SKIP_SCRAPE_HOSTS):
        return None

    try:
        resp = requests.get(
            url,
            timeout=timeout,
            headers={"User-Agent": "Mozilla/5.0 (compatible; ApplyMateBot/1.0)"},
        )
        if resp.status_code >= 400 or "text/html" not in resp.headers.get("Content-Type", ""):
            return None

        soup = BeautifulSoup(resp.text, "lxml")
        for anchor in soup.select("a[href^='mailto:']"):
            href = str(anchor.get("href", ""))
            candidate = href.replace("mailto:", "").split("?", 1)[0].strip()
            email = extract_best_hr_email(candidate)
            if email:
                return email

        return extract_best_hr_email(soup.get_text(" ", strip=True))
    except Exception as exc:
        logger.debug("Skipping HR email scrape for url=%s (%s)", url, exc)
        return None
