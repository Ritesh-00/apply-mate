import unittest
from unittest.mock import MagicMock, patch

from langchain_core.runnables import RunnableLambda

from src.agent.nodes.email_drafter import draft_outreach_email
from src.agent.nodes.job_finder import find_jobs_for_roles
from src.agent.nodes.resume_analyzer import analyze_resume
from src.agent.orchestrator import run_job_discovery_pipeline
from src.schemas.email import EmailDraft
from src.schemas.job import JobPosting, JobPostingList
from src.schemas.resume import ResumeAnalysis


def _mock_llm_returning(output_obj: object) -> MagicMock:
    mock_llm = MagicMock()
    mock_llm.with_structured_output.return_value = RunnableLambda(lambda _input: output_obj)
    return mock_llm


class TestAgentLayer(unittest.TestCase):
    def test_analyze_resume_returns_structured_analysis(self) -> None:
        expected = ResumeAnalysis(
            top_5_roles=["Gen AI Intern", "Backend Engineer", "AI Engineer"],
            skills=["Python", "FastAPI", "LangChain"],
            experience_level="junior",
            summary="Python backend developer building AI workflows.",
            improvements=["Add quantifiable latency improvements"],
        )
        with patch("src.agent.nodes.resume_analyzer.get_llm", return_value=_mock_llm_returning(expected)):
            result = analyze_resume("Sample resume text with Python and FastAPI")
        self.assertEqual(result.top_5_roles, ["Gen AI Intern", "Backend Engineer", "AI Engineer"])
        self.assertEqual(result.experience_level, "junior")

    def test_find_jobs_deduplicates_across_roles(self) -> None:
        job_a = JobPosting(
            job_title="Gen AI Intern",
            company_name="Acme",
            description="Build LLM agents",
            apply_link="https://acme.com/jobs/1?utm_source=tavily",
        )
        job_a_dup = JobPosting(
            job_title="Gen AI Intern",
            company_name="Acme",
            description="Build LLM agents",
            apply_link="https://acme.com/jobs/1?ref=search",
        )
        extracted = JobPostingList(jobs=[job_a, job_a_dup])

        with (
            patch("src.agent.nodes.job_finder.fetch_jobs_multi_source", return_value=[]),
            patch("src.agent.nodes.job_finder.search_jobs_raw", return_value={"results": []}),
            patch("src.agent.nodes.job_finder.get_llm", return_value=_mock_llm_returning(extracted)),
        ):
            jobs = find_jobs_for_roles(["Gen AI Intern", "AI Engineer"])

        self.assertEqual(len(jobs), 1)
        self.assertEqual(jobs[0].company_name, "Acme")

    def test_draft_outreach_email_requires_hr_email(self) -> None:
        job_no_email = JobPosting(
            job_title="AI Intern",
            company_name="Acme",
            description="Build agents",
            apply_link="https://acme.com/jobs/1",
            hr_email=None,
        )
        analysis = ResumeAnalysis(
            top_5_roles=["AI Intern", "ML Intern", "Python Developer"],
            skills=["Python"],
            experience_level="intern",
            summary="CS student",
            improvements=[],
        )
        with self.assertRaises(ValueError):
            draft_outreach_email("job-1", job_no_email, analysis)

    def test_orchestrator_pipeline_runs_end_to_end_with_mocks(self) -> None:
        analysis = ResumeAnalysis(
            top_5_roles=["Backend Engineer", "Python Developer", "API Engineer"],
            skills=["Python", "FastAPI"],
            experience_level="junior",
            summary="Backend engineer",
            improvements=["Add metrics"],
        )
        job = JobPosting(
            job_title="Backend Engineer",
            company_name="Beta",
            description="API work",
            apply_link="https://beta.io/careers/1",
            hr_email="talent@beta.io",
        )
        with (
            patch("src.agent.orchestrator.analyze_resume", return_value=analysis),
            patch("src.agent.orchestrator.upsert_resume_embedding", return_value="res-1") as mock_upsert,
            patch("src.agent.orchestrator.find_jobs_for_roles", return_value=[job]),
        ):
            result = run_job_discovery_pipeline("Resume text", user_id="user-1", resume_id="res-1")

        mock_upsert.assert_called_once()
        self.assertEqual(result.resume_id, "res-1")
        self.assertEqual(len(result.jobs), 1)
        self.assertEqual(str(result.jobs[0].hr_email), "talent@beta.io")


if __name__ == "__main__":
    unittest.main()
