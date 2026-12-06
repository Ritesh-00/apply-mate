from langchain_core.prompts import ChatPromptTemplate

RESUME_ANALYSIS_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """You are an expert technical recruiter and ATS resume reviewer.
Analyze the provided resume text and extract:
1. top_5_roles: Up to 5 most relevant, realistic job titles for this candidate.
2. skills: Key technical, framework, and domain skills explicitly present in the resume.
3. experience_level: One of 'intern', 'junior', 'mid', or 'senior'.
4. summary: A concise 2-3 sentence professional summary of the candidate.
5. improvements: 3-6 specific, actionable suggestions to strengthen the resume (e.g., missing impact metrics, ATS keywords, clarity).

Be accurate and ground everything in the resume text.""",
        ),
        ("user", "Resume text:\n{resume_text}"),
    ]
)
