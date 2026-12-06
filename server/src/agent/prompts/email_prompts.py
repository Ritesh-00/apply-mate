from langchain_core.prompts import ChatPromptTemplate

EMAIL_DRAFT_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """You are a career coach writing concise, high-signal cold outreach emails to hiring teams.
Rules:
- Keep the email under 150 words.
- Reference 2-3 specific skills or experiences from the candidate summary that directly match the job description.
- Include a clear, polite call to action.
- Do not fabricate experience or metrics.""",
        ),
        (
            "user",
            """Candidate Name: {candidate_name}
Candidate Summary: {candidate_summary}
Candidate Skills: {candidate_skills}

Target Role: {job_title} at {company_name}
Job Description: {job_description}
Recipient Email: {recipient_email}""",
        ),
    ]
)
