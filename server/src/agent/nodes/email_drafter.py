from src.agent.llm import get_llm
from src.agent.prompts.email_prompts import EMAIL_DRAFT_PROMPT
from src.core.exceptions import ExternalServiceError
from src.core.logging import get_logger
from src.schemas.email import EmailDraft
from src.schemas.job import JobPosting
from src.schemas.resume import ResumeAnalysis

logger = get_logger(__name__)


def draft_outreach_email(
    job_id: str,
    job: JobPosting,
    resume_analysis: ResumeAnalysis,
    candidate_name: str = "Candidate",
) -> EmailDraft:
    """Draft a personalized outreach email when a hiring contact email is present."""
    if not job.hr_email:
        raise ValueError(f"Job '{job.job_title}' at '{job.company_name}' has no hr_email.")

    try:
        structured_llm = get_llm().with_structured_output(EmailDraft)
        chain = EMAIL_DRAFT_PROMPT | structured_llm
        draft: EmailDraft = chain.invoke(
            {
                "candidate_name": candidate_name,
                "candidate_summary": resume_analysis.summary,
                "candidate_skills": ", ".join(resume_analysis.skills[:12]),
                "job_title": job.job_title,
                "company_name": job.company_name,
                "job_description": job.description,
                "recipient_email": str(job.hr_email),
            }
        )
        # Ensure job_id and recipient_email match our verified values
        return draft.model_copy(update={"job_id": job_id, "recipient_email": job.hr_email})
    except Exception as exc:
        logger.exception("Email drafting failed for job_id=%s", job_id)
        raise ExternalServiceError("Failed to draft outreach email.", detail=str(exc)) from exc
