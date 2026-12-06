from datetime import UTC, datetime
from typing import Any, Literal

from bson import ObjectId
from pymongo import ReturnDocument
from pymongo.database import Database

from src.db.mongo import get_database
from src.schemas.job import JobPosting
from src.utils.url_utils import compute_job_hash, normalize_job_url

JobStatus = Literal["new", "saved", "applied", "emailed", "dismissed"]


class JobRepository:
    """Data-access layer for deduplicated 'jobs' and per-user 'user_jobs' tracking."""

    def __init__(self, db: Database | None = None) -> None:
        self._db = db if db is not None else get_database()
        self._jobs = self._db["jobs"]
        self._user_jobs = self._db["user_jobs"]

    def upsert_job(self, job: JobPosting) -> str:
        """Insert a job if new (by job_hash) or update metadata if already seen; returns job_id."""
        now = datetime.now(UTC)
        normalized_url = normalize_job_url(job.apply_link)
        job_hash = compute_job_hash(normalized_url, job.company_name, job.job_title)

        payload = job.model_dump(mode="json")
        payload["apply_link"] = normalized_url or job.apply_link
        payload["job_hash"] = job_hash

        doc = self._jobs.find_one_and_update(
            {"job_hash": job_hash},
            {
                "$set": {**payload, "last_seen_at": now},
                "$setOnInsert": {"created_at": now},
            },
            upsert=True,
            return_document=ReturnDocument.AFTER,
        )
        return str(doc["_id"])

    def upsert_jobs(self, jobs: list[JobPosting]) -> list[tuple[str, JobPosting]]:
        """Upsert multiple jobs and return (job_id, JobPosting) pairs."""
        return [(self.upsert_job(job), job) for job in jobs]

    def get_job_by_id(self, job_id: str) -> dict[str, Any] | None:
        """Fetch a stored job document by its MongoDB ID."""
        if not ObjectId.is_valid(job_id):
            return None
        doc = self._jobs.find_one({"_id": ObjectId(job_id)})
        if not doc:
            return None
        doc["id"] = str(doc.pop("_id"))
        return doc

    def link_user_job(
        self,
        user_id: str,
        job_id: str,
        match_score: float = 0.0,
        status: JobStatus = "new",
        matched_skills: list[str] | None = None,
        missing_skills: list[str] | None = None,
    ) -> JobStatus:
        """Associate a job with a user without overwriting an existing user status."""
        now = datetime.now(UTC)
        doc = self._user_jobs.find_one_and_update(
            {"user_id": user_id, "job_id": job_id},
            {
                "$set": {
                    "match_score": match_score,
                    "matched_skills": matched_skills or [],
                    "missing_skills": missing_skills or [],
                    "updated_at": now,
                },
                "$setOnInsert": {"status": status, "created_at": now},
            },
            upsert=True,
            return_document=ReturnDocument.AFTER,
        )
        return (doc or {}).get("status", status)

    def update_user_job_status(self, user_id: str, job_id: str, status: JobStatus) -> bool:
        """Update a user's tracking status for a specific job."""
        res = self._user_jobs.update_one(
            {"user_id": user_id, "job_id": job_id},
            {"$set": {"status": status, "updated_at": datetime.now(UTC)}},
        )
        return res.matched_count > 0

    def list_user_jobs(self, user_id: str, status: JobStatus | None = None) -> list[dict[str, Any]]:
        """Return user-job tracking records populated with full job details."""
        query: dict[str, Any] = {"user_id": user_id}
        if status:
            query["status"] = status
        links = list(self._user_jobs.find(query).sort("updated_at", -1))
        if not links:
            return []

        job_oids = [ObjectId(link["job_id"]) for link in links if ObjectId.is_valid(link["job_id"])]
        jobs_by_id: dict[str, dict[str, Any]] = {}
        if job_oids:
            for job_doc in self._jobs.find({"_id": {"$in": job_oids}}):
                jobs_by_id[str(job_doc["_id"])] = job_doc

        results: list[dict[str, Any]] = []
        for link in links:
            job_doc = jobs_by_id.get(link["job_id"])
            if not job_doc:
                continue
            results.append(
                {
                    "job_id": link["job_id"],
                    "job_title": job_doc.get("job_title", ""),
                    "company_name": job_doc.get("company_name", ""),
                    "location": job_doc.get("location", "Not specified"),
                    "work_mode": job_doc.get("work_mode", "unknown"),
                    "employment_type": job_doc.get("employment_type", "unknown"),
                    "salary_range": job_doc.get("salary_range"),
                    "description": job_doc.get("description", ""),
                    "apply_link": job_doc.get("apply_link", ""),
                    "hr_email": job_doc.get("hr_email"),
                    "source_platform": job_doc.get("source_platform", "web"),
                    "match_score": float(link.get("match_score", 0.0)),
                    "matched_skills": list(link.get("matched_skills", [])),
                    "missing_skills": list(link.get("missing_skills", [])),
                    "status": link.get("status", "new"),
                }
            )
        return results
