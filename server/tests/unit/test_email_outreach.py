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
            send_email(
                "hr@acme.com",
                "Application",
                "Interested in the AI Intern role.",
                attachment_bytes=b"%PDF-1.4 fake-resume",
                attachment_filename="Ritesh_Resume.pdf",
            )

        smtp_instance = mock_smtp.return_value.__enter__.return_value
        smtp_instance.starttls.assert_called_once()
        smtp_instance.login.assert_called_once_with("me@example.com", "secret")
        smtp_instance.send_message.assert_called_once()
        sent_msg = smtp_instance.send_message.call_args.args[0]
        attachments = list(sent_msg.iter_attachments())
        self.assertEqual(len(attachments), 1)
        self.assertEqual(attachments[0].get_filename(), "Ritesh_Resume.pdf")
        self.assertEqual(attachments[0].get_content_type(), "application/pdf")
        self.assertEqual(attachments[0].get_payload(decode=True), b"%PDF-1.4 fake-resume")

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

        with patch(
            "src.services.email_service.get_latest_resume_file",
            return_value=("cv.pdf", b"%PDF-1.4 bytes"),
        ):
            result = send_job_outreach("user-1", draft, dry_run=True, job_repo=mock_repo)
        self.assertEqual(result["status"], "dry_run")
        self.assertEqual(result["attachment"], "cv.pdf")
        mock_repo.update_user_job_status.assert_called_once_with(
            user_id="user-1", job_id="job-1", status="emailed"
        )

    def test_send_job_outreach_attaches_resume_to_live_send(self) -> None:
        mock_repo = MagicMock()
        mock_repo.update_user_job_status.return_value = True
        draft = EmailDraft(
            job_id="job-1",
            recipient_email="hr@acme.com",
            subject="AI Intern Application",
            body="Hi team, please find my attached resume for the AI Intern role.",
        )

        with (
            patch("src.services.email_service.get_latest_resume_file", return_value=("Ritesh.pdf", b"%PDF-1.4 cv")),
            patch("src.services.email_service.send_email") as mock_send,
        ):
            result = send_job_outreach("user-1", draft, dry_run=False, attach_resume=True, job_repo=mock_repo)

        self.assertEqual(result["attachment"], "Ritesh.pdf")
        mock_send.assert_called_once_with(
            to_email="hr@acme.com",
            subject="AI Intern Application",
            body=draft.body,
            attachment_bytes=b"%PDF-1.4 cv",
            attachment_filename="Ritesh.pdf",
        )


if __name__ == "__main__":
    unittest.main()
