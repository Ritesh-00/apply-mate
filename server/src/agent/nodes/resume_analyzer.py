from src.agent.llm import get_llm
from src.agent.prompts.resume_prompts import RESUME_ANALYSIS_PROMPT
from src.core.exceptions import ExternalServiceError
from src.core.logging import get_logger
from src.schemas.resume import ResumeAnalysis

logger = get_logger(__name__)


def analyze_resume(resume_text: str) -> ResumeAnalysis:
    """Extract roles, skills, experience level, summary, and improvements from resume text."""
    if not resume_text.strip():
        raise ValueError("resume_text must not be empty.")

    try:
        structured_llm = get_llm().with_structured_output(ResumeAnalysis)
        chain = RESUME_ANALYSIS_PROMPT | structured_llm
        result: ResumeAnalysis = chain.invoke({"resume_text": resume_text})
        logger.info(
            "Analyzed resume: level=%s roles=%d skills=%d",
            result.experience_level,
            len(result.top_5_roles),
            len(result.skills),
        )
        return result
    except Exception as exc:
        logger.exception("Resume analysis failed")
        raise ExternalServiceError("Failed to analyze resume with LLM.", detail=str(exc)) from exc
