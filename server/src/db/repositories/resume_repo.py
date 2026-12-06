from datetime import UTC, datetime
from typing import Any

from bson import ObjectId
from pymongo import DESCENDING
from pymongo.database import Database

from src.db.mongo import get_database
from src.schemas.resume import ResumeAnalysis


class ResumeRepository:
    """Data-access layer for the 'resumes' collection."""

    def __init__(self, db: Database | None = None) -> None:
        self._db = db if db is not None else get_database()
        self._col = self._db["resumes"]

    def save_resume(
        self,
        user_id: str,
        filename: str,
        raw_text: str,
        analysis: ResumeAnalysis,
        file_path: str | None = None,
    ) -> str:
        now = datetime.now(UTC)
        doc = {
            "user_id": user_id,
            "filename": filename,
            "raw_text": raw_text,
            "analysis": analysis.model_dump(),
            "file_path": file_path,
            "created_at": now,
        }
        res = self._col.insert_one(doc)
        return str(res.inserted_id)

    def get_by_id(self, resume_id: str) -> dict[str, Any] | None:
        if not ObjectId.is_valid(resume_id):
            return None
        doc = self._col.find_one({"_id": ObjectId(resume_id)})
        if not doc:
            return None
        doc["id"] = str(doc.pop("_id"))
        return doc

    def get_latest_by_user(self, user_id: str) -> dict[str, Any] | None:
        doc = self._col.find_one({"user_id": user_id}, sort=[("created_at", DESCENDING)])
        if not doc:
            return None
        doc["id"] = str(doc.pop("_id"))
        return doc
