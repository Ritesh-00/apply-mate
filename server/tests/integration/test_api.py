import unittest
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

from src.core.exceptions import NotFoundError
from src.core.security import create_access_token
from src.main import create_app
from src.schemas.auth import TokenResponse, UserPublicResponse
from src.schemas.email import EmailDraft
from src.schemas.resume import ResumeAnalysis, ResumeUploadResponse


class TestApiV1(unittest.TestCase):
    client: TestClient
    auth_headers: dict[str, str]

    @classmethod
    def setUpClass(cls) -> None:
        with patch("src.main.ensure_indexes"):
            cls.client = TestClient(create_app())
            cls.client.__enter__()
        cls.auth_headers = {"Authorization": f"Bearer {create_access_token('user-1')}"}

    @classmethod
    def tearDownClass(cls) -> None:
        cls.client.__exit__(None, None, None)

    def test_health_endpoint(self) -> None:
        mock_client = MagicMock()
        mock_client.admin.command.return_value = {"ok": 1}
        with patch("src.api.v1.health.get_mongo_client", return_value=mock_client):
            resp = self.client.get("/api/v1/health")

        self.assertEqual(resp.status_code, 200)
        body = resp.json()
        self.assertEqual(body["status"], "ok")
        self.assertEqual(body["mongodb"], "ok")

    def test_protected_route_requires_bearer_token(self) -> None:
        resp = self.client.get("/api/v1/resumes/latest")
        self.assertEqual(resp.status_code, 401)

    def test_auth_register_login_and_me(self) -> None:
        user_pub = UserPublicResponse(id="user-1", email="ritesh@example.com", full_name="Ritesh")
        with patch("src.api.v1.auth.register_user", return_value=user_pub):
            reg = self.client.post(
                "/api/v1/auth/register",
                json={"email": "ritesh@example.com", "password": "Password123!", "full_name": "Ritesh"},
            )
        self.assertEqual(reg.status_code, 201)

        token_resp = TokenResponse(access_token=create_access_token("user-1"), user=user_pub)
        with patch("src.api.v1.auth.authenticate_user", return_value=token_resp):
            login = self.client.post(
                "/api/v1/auth/login",
                json={"email": "ritesh@example.com", "password": "Password123!"},
            )
        self.assertEqual(login.status_code, 200)

        with patch("src.api.v1.auth.get_user_profile", return_value=user_pub):
            me = self.client.get("/api/v1/auth/me", headers=self.auth_headers)
        self.assertEqual(me.status_code, 200)
        self.assertEqual(me.json()["id"], "user-1")

    def test_upload_resume_endpoint(self) -> None:
        fake_response = ResumeUploadResponse(
            resume_id="res-1",
            user_id="user-1",
            filename="cv.pdf",
            analysis=ResumeAnalysis(
                top_5_roles=["AI Intern", "Backend Intern", "Python Dev"],
                skills=["Python"],
                experience_level="intern",
                summary="Student",
                improvements=["Add projects"],
            ),
        )
        with patch("src.api.v1.resumes.process_and_store_resume", return_value=fake_response):
            resp = self.client.post(
                "/api/v1/resumes/upload",
                headers=self.auth_headers,
                files={"file": ("cv.pdf", b"%PDF-1.4 sample", "application/pdf")},
            )

        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()["resume_id"], "res-1")

    def test_domain_not_found_maps_to_404(self) -> None:
        with patch("src.api.v1.resumes.get_latest_resume_details", side_effect=NotFoundError("No resume found")):
            resp = self.client.get("/api/v1/resumes/latest", headers=self.auth_headers)

        self.assertEqual(resp.status_code, 404)
        self.assertEqual(resp.json()["error"], "No resume found")

    def test_outreach_draft_and_send_endpoints(self) -> None:
        draft = EmailDraft(
            job_id="job-1",
            recipient_email="hr@acme.com",
            subject="Application for AI Intern",
            body="Hello team, I am excited to apply for the AI Intern role.",
        )
        with patch("src.api.v1.outreach.draft_job_outreach", return_value=draft):
            draft_resp = self.client.post(
                "/api/v1/outreach/draft",
                headers=self.auth_headers,
                json={"job_id": "job-1", "candidate_name": "Ritesh"},
            )
        self.assertEqual(draft_resp.status_code, 200)
        self.assertEqual(draft_resp.json()["recipient_email"], "hr@acme.com")

        with patch(
            "src.api.v1.outreach.send_job_outreach",
            return_value={"status": "dry_run", "job_id": "job-1", "recipient": "hr@acme.com"},
        ):
            send_resp = self.client.post(
                "/api/v1/outreach/send",
                headers=self.auth_headers,
                json={"draft": draft.model_dump(mode="json"), "dry_run": True},
            )
        self.assertEqual(send_resp.status_code, 200)
        self.assertEqual(send_resp.json()["status"], "dry_run")

        with (
            patch("src.api.v1.outreach.JobRepository") as mock_repo_cls,
            patch("src.api.v1.outreach.get_latest_resume_analysis", return_value=("r1", "raw", ResumeAnalysis(
                top_5_roles=["AI Intern", "Backend Intern", "Python Dev"],
                skills=["Python"],
                experience_level="intern",
                summary="Student",
                improvements=[],
            ))),
            patch("src.api.v1.outreach.auto_send_outreach_for_jobs", return_value=[]),
        ):
            mock_repo_cls.return_value.list_user_jobs.return_value = [
                {
                    "job_id": "job-1",
                    "job_title": "AI Intern",
                    "company_name": "Acme",
                    "description": "Build agents",
                    "apply_link": "https://acme.com/1",
                    "hr_email": "hr@acme.com",
                    "match_score": 80.0,
                    "status": "new",
                }
            ]
            auto_resp = self.client.post(
                "/api/v1/outreach/auto-send",
                headers=self.auth_headers,
                json={"min_match_score": 55, "max_emails": 5, "dry_run": True},
            )
        self.assertEqual(auto_resp.status_code, 200)


if __name__ == "__main__":
    unittest.main()
