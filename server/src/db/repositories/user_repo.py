from datetime import UTC, datetime
from typing import Any

from bson import ObjectId
from pymongo.database import Database
from pymongo.errors import DuplicateKeyError

from src.core.exceptions import ApplyMateError
from src.db.mongo import get_database


def _serialize_doc(doc: dict[str, Any] | None) -> dict[str, Any] | None:
    if doc is None:
        return None
    result = dict(doc)
    if "_id" in result:
        result["id"] = str(result.pop("_id"))
    return result


class UserRepository:
    """Data-access layer for the 'users' collection."""

    def __init__(self, db: Database | None = None) -> None:
        self._db = db if db is not None else get_database()
        self._col = self._db["users"]

    def create_user(self, email: str, password_hash: str, full_name: str) -> dict[str, Any]:
        now = datetime.now(UTC)
        payload = {
            "email": email.strip().lower(),
            "password_hash": password_hash,
            "full_name": full_name.strip(),
            "created_at": now,
            "updated_at": now,
        }
        try:
            res = self._col.insert_one(payload)
        except DuplicateKeyError as exc:
            raise ApplyMateError(f"User with email '{email}' already exists.") from exc

        payload["id"] = str(res.inserted_id)
        payload.pop("_id", None)
        return payload

    def get_by_email(self, email: str) -> dict[str, Any] | None:
        return _serialize_doc(self._col.find_one({"email": email.strip().lower()}))

    def get_by_id(self, user_id: str) -> dict[str, Any] | None:
        if not ObjectId.is_valid(user_id):
            return None
        return _serialize_doc(self._col.find_one({"_id": ObjectId(user_id)}))
