import unittest
from unittest.mock import MagicMock, patch

from pydantic import SecretStr

from src.core.exceptions import ApplyMateError, ConfigurationError, NotFoundError
from src.integrations.email_sender import send_email
from src.schemas.email import EmailDraft
from src.schemas.resume import ResumeAnalysis
from src.services.email_service import draft_job_outreach, send_job_outreach


class TestEmailOutreach(unittest.TestCase):
    def test_send_email_raises_configuration_error_when_smtp_missing(self) -> None:
        mock_settings = MagicMock(SMTP_HOST=None, SMTP_USERNAME=None, SMTP_PASSWORD=None)
        with patch("src.integrations.email_sender.get_settings", return_value=mock_settings):
            with self.assertRaises(ConfigurationError):
                send_email("hr@acme.com", "Hello", "Test body content here.")

    def test_send_email_calls_smtp_starttls_and_login(self) -> None:
        mock_settings = MagicMock(
            SMTP_HOST="smtp.example.com",
            SMTP_PORT=587,
            SMTP_USERNAME="me@example.com",
            SMTP_PASSWORD=SecretStr("secret"),
            SMTP_FROM_EMAIL="me@example.com",
            SMTP_USE_TLS=True,
        )
        with (
            patch("src.integrations.email_sender.get_settings", return_value=mock_settings),
            patch("src.integrations.email_sender.smtplib.SMTP") as mock_smtp,
        ):
            send_email("hr@acme.com", "Application", "Interested in the AI Intern role.")

        smtp_instance = mock_smtp.return_value.__enter__.return_value
        smtp_instance.starttls.assert_called_once()
        smtp_instance.login.assert_called_once_with("me@example.com", "secret")
        smtp_instance.send_message.assert_called_once()

    def test_draft_job_outreach_missing_job_raises_not_found(self) -> None:
        mock_repo = MagicMock()
        mock_repo.get_job_by_id.return_value = None
        with self.assertRaises(NotFoundError):
            draft_job_outreach("user-1", "job-1", job_repo=mock_repo)

    def test_draft_job_outreach_missing_hr_email_raises_error(self) -> None:
        mock_repo = MagicMock()
        mock_repo.get_job_by_id.return_value = {
            "id": "job-1",
            "job_title": "AI Intern",
            "company_name": "Acme",
            "description": "Build agents",
            "apply_link": "https://acme.com/1",
            "hr_email": None,
        }
        with self.assertRaises(ApplyMateError):
            draft_job_outreach("user-1", "job-1", job_repo=mock_repo)

    def test_draft_and_send_dry_run_updates_status_to_emailed(self) -> None:
        mock_repo = MagicMock()
        mock_repo.get_job_by_id.return_value = {
            "id": "job-1",
            "job_title": "AI Intern",
            "company_name": "Acme",
            "description": "Build agents",
            "apply_link": "https://acme.com/1",
            "hr_email": "hr@acme.com",
        }
        mock_repo.update_user_job_status.return_value = True
        analysis = ResumeAnalysis(
            top_5_roles=["AI Intern", "Backend Intern", "Python Dev"],
            skills=["Python"],
            experience_level="intern",
            summary="Student",
            improvements=[],
        )
        expected_draft = EmailDraft(
            job_id="job-1",
            recipient_email="hr@acme.com",
            subject="AI Intern Application",
            body="Hi team, I have strong Python experience and would love to contribute.",
        )

        with (
            patch("src.services.email_service.get_latest_resume_analysis", return_value=("r1", "raw", analysis)),
            patch("src.services.email_service.draft_outreach_email", return_value=expected_draft),
        ):
            draft = draft_job_outreach("user-1", "job-1", candidate_name="Ritesh", job_repo=mock_repo)

        result = send_job_outreach("user-1", draft, dry_run=True, job_repo=mock_repo)
        self.assertEqual(result["status"], "dry_run")
        mock_repo.update_user_job_status.assert_called_once_with(
            user_id="user-1", job_id="job-1", status="emailed"
        )


if __name__ == "__main__":
    unittest.main()
