import unittest
from unittest.mock import MagicMock

from bson import ObjectId
from pymongo.errors import DuplicateKeyError

from src.core.exceptions import ApplyMateError
from src.db.mongo import ensure_indexes
from src.db.repositories.job_repo import JobRepository
from src.db.repositories.resume_repo import ResumeRepository
from src.db.repositories.user_repo import UserRepository
from src.schemas.job import JobPosting
from src.schemas.resume import ResumeAnalysis


class TestRepositories(unittest.TestCase):
    def test_ensure_indexes_creates_all_expected_indexes(self) -> None:
        collections = {name: MagicMock() for name in ("users", "resumes", "jobs", "user_jobs")}
        mock_db = MagicMock()
        mock_db.__getitem__.side_effect = collections.__getitem__

        ensure_indexes(db=mock_db)
        for col in collections.values():
            col.create_index.assert_called_once()

    def test_user_repository_duplicate_email_raises_domain_error(self) -> None:
        mock_db = MagicMock()
        mock_db["users"].insert_one.side_effect = DuplicateKeyError("duplicate")
        repo = UserRepository(db=mock_db)

        with self.assertRaises(ApplyMateError):
            repo.create_user("test@example.com", "hashed", "Test User")

    def test_resume_repository_saves_and_returns_id(self) -> None:
        mock_db = MagicMock()
        inserted_id = ObjectId()
        mock_db["resumes"].insert_one.return_value = MagicMock(inserted_id=inserted_id)

        repo = ResumeRepository(db=mock_db)
        analysis = ResumeAnalysis(
            top_5_roles=["AI Intern", "Backend Engineer", "ML Engineer"],
            skills=["Python", "MongoDB"],
            experience_level="junior",
            summary="Python engineer",
            improvements=["Add benchmarks"],
        )
        res_id = repo.save_resume("user-1", "resume.pdf", "Full text", analysis)
        self.assertEqual(res_id, str(inserted_id))

    def test_job_repository_upsert_uses_normalized_hash(self) -> None:
        mock_db = MagicMock()
        job_oid = ObjectId()
        mock_db["jobs"].find_one_and_update.return_value = {"_id": job_oid}

        repo = JobRepository(db=mock_db)
        job = JobPosting(
            job_title="AI Intern",
            company_name="Acme",
            description="Build agents",
            apply_link="https://acme.com/jobs/1/?utm_source=tavily",
        )
        job_id = repo.upsert_job(job)

        self.assertEqual(job_id, str(job_oid))
        call_args = mock_db["jobs"].find_one_and_update.call_args
        filter_query = call_args.args[0]
        self.assertIn("job_hash", filter_query)
        self.assertEqual(len(filter_query["job_hash"]), 64)


if __name__ == "__main__":
    unittest.main()
