import math
from typing import Any

import pandas as pd
import requests
from bs4 import BeautifulSoup
from jobspy import scrape_jobs

from src.core.logging import get_logger
from src.schemas.job import JobEmploymentType, JobPosting, JobSearchFilters, JobWorkMode
from src.utils.email_extractor import extract_best_hr_email, scrape_hr_email_from_url

logger = get_logger(__name__)

_INDIA_HINTS = (
    "india",
    "bengaluru",
    "bangalore",
    "mumbai",
    "delhi",
    "noida",
    "gurgaon",
    "gurugram",
    "hyderabad",
    "pune",
    "chennai",
    "kolkata",
)


def _safe_str(val: Any, default: str = "") -> str:
    if val is None:
        return default
    if isinstance(val, float) and math.isnan(val):
        return default
    text = str(val).strip()
    return default if text.lower() in ("nan", "none", "") else text


def _infer_indeed_country(location: str | None) -> str:
    if not location:
        return "USA"
    lowered = location.lower()
    if any(hint in lowered for hint in _INDIA_HINTS):
        return "India"
    if "uk" in lowered or "london" in lowered or "united kingdom" in lowered:
        return "UK"
    if "canada" in lowered or "toronto" in lowered or "vancouver" in lowered:
        return "Canada"
    if "germany" in lowered or "berlin" in lowered:
        return "Germany"
    return "USA"


def _format_salary(row: dict[str, Any]) -> str | None:
    min_amt = row.get("min_amount")
    max_amt = row.get("max_amount")
    currency = _safe_str(row.get("currency"), "USD")
    interval = _safe_str(row.get("interval"), "")

    has_min = isinstance(min_amt, (int, float)) and not math.isnan(min_amt)
    has_max = isinstance(max_amt, (int, float)) and not math.isnan(max_amt)
    if not has_min and not has_max:
        return None

    if has_min and has_max:
        base = f"{currency} {int(min_amt):,} - {int(max_amt):,}"
    elif has_min:
        base = f"{currency} {int(min_amt):,}+"
    else:
        base = f"Up to {currency} {int(max_amt):,}"

    return f"{base} / {interval}" if interval else base


def _pick_hr_email(raw_emails: Any, description: str, direct_url: str) -> str | None:
    if isinstance(raw_emails, list) and raw_emails:
        joined = " ".join(str(e) for e in raw_emails)
        found = extract_best_hr_email(joined)
        if found:
            return found
    elif isinstance(raw_emails, str) and raw_emails.strip():
        found = extract_best_hr_email(raw_emails)
        if found:
            return found

    from_desc = extract_best_hr_email(description)
    if from_desc:
        return from_desc

    if direct_url:
        return scrape_hr_email_from_url(direct_url)
    return None


def _map_job_type(raw_type: str, title: str) -> JobEmploymentType:
    combined = f"{raw_type} {title}".lower()
    if "intern" in combined:
        return "internship"
    if "full" in combined or "contract" in combined or "part" in combined:
        return "job"
    return "unknown"


def _map_work_mode(is_remote: Any, location: str, description: str) -> JobWorkMode:
    if is_remote is True:
        return "remote"
    combined = f"{location} {description[:500]}".lower()
    if "remote" in combined:
        return "remote"
    if "hybrid" in combined:
        return "hybrid"
    if "on-site" in combined or "onsite" in combined:
        return "onsite"
    return "unknown"


def fetch_from_jobspy(
    role: str,
    filters: JobSearchFilters | None = None,
    results_wanted: int = 5,
) -> list[JobPosting]:
    """Fetch structured job postings from LinkedIn, Indeed, and Naukri using python-jobspy."""
    location = filters.location if filters and filters.location else None
    country = _infer_indeed_country(location)
    sites = ["indeed", "linkedin", "naukri"] if country == "India" else ["indeed", "linkedin"]

    job_type = None
    if filters:
        if filters.employment_type == "internship":
            job_type = "internship"
        elif filters.employment_type == "job":
            job_type = "fulltime"

    is_remote = bool(filters and filters.work_mode == "remote")

    try:
        df: pd.DataFrame = scrape_jobs(
            site_name=sites,
            search_term=role,
            location=location or "",
            is_remote=is_remote,
            job_type=job_type,
            results_wanted=results_wanted,
            country_indeed=country,
            linkedin_fetch_description=True,
            description_format="markdown",
            verbose=0,
        )
    except Exception as exc:
        logger.warning("JobSpy fetch failed for role='%s': %s", role, exc)
        return []

    if df is None or df.empty:
        return []

    postings: list[JobPosting] = []
    for record in df.to_dict(orient="records"):
        title = _safe_str(record.get("title"))
        company = _safe_str(record.get("company"), "Unknown Company")
        apply_link = _safe_str(record.get("job_url_direct")) or _safe_str(record.get("job_url"))
        if not title or not apply_link:
            continue

        description = _safe_str(record.get("description"), f"{title} at {company}")
        loc_str = _safe_str(record.get("location"), "Not specified")
        direct_url = _safe_str(record.get("job_url_direct"))
        hr_email = _pick_hr_email(record.get("emails"), description, direct_url)

        try:
            postings.append(
                JobPosting(
                    job_title=title,
                    company_name=company,
                    location=loc_str,
                    work_mode=_map_work_mode(record.get("is_remote"), loc_str, description),
                    employment_type=_map_job_type(_safe_str(record.get("job_type")), title),
                    salary_range=_format_salary(record),
                    description=description[:6000],
                    apply_link=apply_link,
                    hr_email=hr_email,
                    source_platform=_safe_str(record.get("site"), "jobspy"),
                )
            )
        except Exception as exc:
            logger.debug("Skipping invalid JobSpy record (%s)", exc)

    logger.info("JobSpy returned %d structured jobs for role='%s'", len(postings), role)
    return postings


def fetch_from_arbeitnow(
    role: str,
    filters: JobSearchFilters | None = None,
    limit: int = 5,
) -> list[JobPosting]:
    """Fetch free keyless ATS-backed tech jobs from Arbeitnow and match by role keywords."""
    try:
        resp = requests.get("https://www.arbeitnow.com/api/job-board-api", timeout=8)
        if resp.status_code != 200:
            return []
        items = resp.json().get("data", [])
    except Exception as exc:
        logger.warning("Arbeitnow fetch failed: %s", exc)
        return []

    role_tokens = [tok for tok in role.lower().split() if len(tok) > 2]
    matches: list[JobPosting] = []

    for item in items:
        title = _safe_str(item.get("title"))
        url = _safe_str(item.get("url"))
        if not title or not url:
            continue

        raw_html = _safe_str(item.get("description"))
        plain_desc = BeautifulSoup(raw_html, "lxml").get_text("\n", strip=True) if raw_html else title
        haystack = f"{title} {plain_desc[:600]}".lower()

        if role_tokens and not any(tok in haystack for tok in role_tokens):
            continue

        is_remote = bool(item.get("remote"))
        if filters and filters.work_mode == "remote" and not is_remote:
            continue

        hr_email = extract_best_hr_email(plain_desc)
        try:
            matches.append(
                JobPosting(
                    job_title=title,
                    company_name=_safe_str(item.get("company_name"), "Unknown Company"),
                    location=_safe_str(item.get("location"), "Remote" if is_remote else "Not specified"),
                    work_mode="remote" if is_remote else "onsite",
                    employment_type="internship" if "intern" in title.lower() else "job",
                    salary_range=None,
                    description=plain_desc[:6000],
                    apply_link=url,
                    hr_email=hr_email,
                    source_platform="arbeitnow",
                )
            )
        except Exception:
            continue

        if len(matches) >= limit:
            break

    logger.info("Arbeitnow returned %d matching jobs for role='%s'", len(matches), role)
    return matches


def fetch_jobs_multi_source(
    role: str,
    filters: JobSearchFilters | None = None,
    max_results: int = 5,
) -> list[JobPosting]:
    """Fetch structured jobs across free job boards (JobSpy + Arbeitnow)."""
    combined: list[JobPosting] = []
    combined.extend(fetch_from_jobspy(role=role, filters=filters, results_wanted=max_results))
    if len(combined) < max_results:
        combined.extend(fetch_from_arbeitnow(role=role, filters=filters, limit=max_results))
    return combined
