import unittest
from unittest.mock import MagicMock, patch

import pandas as pd

from src.integrations.job_fetcher import fetch_from_jobspy
from src.schemas.email import EmailDraft
from src.schemas.job import JobSearchFilters, MatchedJobResponse
from src.schemas.resume import ResumeAnalysis
from src.services.email_service import auto_send_outreach_for_jobs
from src.utils.email_extractor import extract_best_hr_email


class TestJobDiscoveryAndAutoOutreach(unittest.TestCase):
    def test_extract_best_hr_email_prefers_hiring_and_ignores_noreply(self) -> None:
        text = "Do not reply to noreply@company.com or icon@2x.png. Contact info@acme.io or careers@acme.io!"
        self.assertEqual(extract_best_hr_email(text), "careers@acme.io")

    def test_fetch_from_jobspy_parses_dataframe_and_extracts_email(self) -> None:
        df = pd.DataFrame(
            [
                {
                    "title": "AI Intern",
                    "company": "Acme AI",
                    "location": "Bengaluru, India",
                    "job_url": "https://indeed.com/viewjob?jk=1",
                    "job_url_direct": "",
                    "description": "Build LLM pipelines. Send CV to talent@acmeai.io",
                    "is_remote": True,
                    "job_type": "internship",
                    "min_amount": 30000.0,
                    "max_amount": 50000.0,
                    "currency": "INR",
                    "interval": "monthly",
                    "emails": None,
                    "site": "indeed",
                }
            ]
        )
        filters = JobSearchFilters(employment_type="internship", work_mode="remote", location="India")
        with patch("src.integrations.job_fetcher.scrape_jobs", return_value=df) as mock_scrape:
            jobs = fetch_from_jobspy("AI Intern", filters=filters, results_wanted=5)

        self.assertEqual(len(jobs), 1)
        self.assertEqual(str(jobs[0].hr_email), "talent@acmeai.io")
        self.assertEqual(jobs[0].work_mode, "remote")
        self.assertEqual(jobs[0].employment_type, "internship")
        self.assertIn("INR 30,000 - 50,000", jobs[0].salary_range or "")
        self.assertEqual(mock_scrape.call_args.kwargs["country_indeed"], "India")

    def test_auto_send_outreach_respects_threshold_dedup_and_cap(self) -> None:
        analysis = ResumeAnalysis(
            top_5_roles=["AI Intern", "Backend Engineer", "Python Dev"],
            skills=["Python", "FastAPI"],
            experience_level="intern",
            summary="Python AI engineer",
            improvements=[],
        )
        jobs = [
            MatchedJobResponse(
                job_id="j1",
                job_title="AI Intern",
                company_name="Acme",
                description="LLM work",
                apply_link="https://acme.com/1",
                hr_email="hr@acme.com",
                match_score=85.0,
                status="new",
            ),
            MatchedJobResponse(
                job_id="j2",
                job_title="Already Emailed",
                company_name="Beta",
                description="LLM work",
                apply_link="https://beta.com/2",
                hr_email="hr@beta.com",
                match_score=90.0,
                status="emailed",
            ),
            MatchedJobResponse(
                job_id="j3",
                job_title="Low Match",
                company_name="Gamma",
                description="Java",
                apply_link="https://gamma.com/3",
                hr_email="hr@gamma.com",
                match_score=40.0,
                status="new",
            ),
        ]
        mock_repo = MagicMock()
        mock_repo.update_user_job_status.return_value = True

        fake_draft = EmailDraft(
            job_id="j1",
            recipient_email="hr@acme.com",
            subject="AI Intern Application",
            body="Hello Acme team, I would love to apply for the AI Intern position.",
        )

        with (
            patch("src.services.email_service.draft_outreach_email", return_value=fake_draft) as mock_draft,
            patch(
                "src.services.email_service.get_latest_resume_file",
                return_value=("Ritesh.pdf", b"%PDF-1.4 resume"),
            ),
            patch("src.services.email_service.send_email") as mock_send,
        ):
            updated = auto_send_outreach_for_jobs(
                user_id="user-1",
                jobs=jobs,
                analysis=analysis,
                candidate_name="Ritesh",
                min_match_score=55.0,
                max_emails=5,
                dry_run=False,
                job_repo=mock_repo,
            )

        mock_draft.assert_called_once()
        mock_send.assert_called_once()
        self.assertEqual(updated[0].status, "emailed")
        self.assertEqual(updated[1].status, "emailed")
        self.assertEqual(updated[2].status, "new")


if __name__ == "__main__":
    unittest.main()
