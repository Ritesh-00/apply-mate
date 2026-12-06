import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from src.core.exceptions import DocumentParseError, NotFoundError
from src.schemas.job import JobPosting
from src.schemas.resume import ResumeAnalysis
from src.services.job_service import discover_and_match_jobs, update_user_job_status
from src.services.resume_service import get_latest_resume_file, process_and_store_resume


class TestServices(unittest.TestCase):
    def test_process_and_store_resume_rejects_non_pdf(self) -> None:
        with self.assertRaises(DocumentParseError):
            process_and_store_resume("user-1", "resume.docx", b"abc")

    def test_process_and_store_resume_happy_path(self) -> None:
        analysis = ResumeAnalysis(
            top_5_roles=["Backend Engineer", "AI Engineer", "Python Dev"],
            skills=["Python", "FastAPI", "MongoDB"],
            experience_level="junior",
            summary="Backend developer",
            improvements=["Add metrics"],
        )
        mock_repo = MagicMock()
        mock_repo.save_resume.return_value = "res-123"

        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_pdf = Path(tmp_dir) / "cv.pdf"
            tmp_pdf.write_bytes(b"%PDF-1.4")
            with (
                patch("src.services.resume_service.extract_text_from_pdf_bytes", return_value="Resume text"),
                patch("src.services.resume_service.analyze_resume", return_value=analysis),
                patch("src.services.resume_service._persist_resume_pdf", return_value=tmp_pdf),
                patch("src.services.resume_service.upsert_resume_embedding") as mock_embed,
            ):
                res = process_and_store_resume("user-1", "cv.pdf", b"%PDF-1.4", resume_repo=mock_repo)

            self.assertEqual(res.resume_id, "res-123")
            mock_repo.save_resume.assert_called_once()
            self.assertEqual(mock_repo.save_resume.call_args.kwargs["file_path"], str(tmp_pdf))
            mock_embed.assert_called_once()

            mock_repo.get_latest_by_user.return_value = {"filename": "cv.pdf", "file_path": str(tmp_pdf)}
            loaded = get_latest_resume_file("user-1", resume_repo=mock_repo)
            self.assertEqual(loaded, ("cv.pdf", b"%PDF-1.4"))

    def test_discover_and_match_jobs_ranks_by_semantic_score(self) -> None:
        analysis = ResumeAnalysis(
            top_5_roles=["AI Intern", "Backend Intern", "Python Intern"],
            skills=["Python", "FastAPI"],
            experience_level="intern",
            summary="Student",
            improvements=[],
        )
        job1 = JobPosting(
            job_title="AI Intern",
            company_name="Acme",
            description="Requires Python and FastAPI",
            apply_link="https://acme.com/1",
        )
        job2 = JobPosting(
            job_title="Java Intern",
            company_name="Beta",
            description="Requires Java",
            apply_link="https://beta.com/2",
        )
        mock_repo = MagicMock()
        mock_repo.upsert_jobs.return_value = [("j1", job1), ("j2", job2)]
        mock_repo.link_user_job.return_value = "new"

        doc1 = MagicMock(metadata={"job_id": "j1"})
        doc2 = MagicMock(metadata={"job_id": "j2"})

        with (
            patch("src.services.job_service.get_latest_resume_analysis", return_value=("r1", "Python dev", analysis)),
            patch("src.services.job_service.find_jobs_for_roles", return_value=[job1, job2]),
            patch("src.services.job_service.upsert_job_embedding"),
            patch("src.services.job_service.search_matching_jobs", return_value=[(doc1, 0.2), (doc2, 1.4)]),
        ):
            ranked = discover_and_match_jobs("user-1", job_repo=mock_repo)

        self.assertEqual(len(ranked), 2)
        self.assertEqual(ranked[0].job_id, "j1")
        self.assertGreater(ranked[0].match_score, ranked[1].match_score)
        self.assertEqual(ranked[0].matched_skills, ["Python", "FastAPI"])

    def test_update_user_job_status_raises_not_found(self) -> None:
        mock_repo = MagicMock()
        mock_repo.update_user_job_status.return_value = False
        with self.assertRaises(NotFoundError):
            update_user_job_status("user-1", "missing-job", "applied", job_repo=mock_repo)


if __name__ == "__main__":
    unittest.main()
