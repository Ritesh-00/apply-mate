from langchain_core.prompts import ChatPromptTemplate

JOB_EXTRACTION_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """You are a precise data extraction assistant.
Extract individual job postings from the provided search results.

Rules:
- Only include actual job or internship postings with a valid apply_link.
- Skip generic blog posts, career advice articles, or aggregate search pages without a specific role.
- Set hr_email ONLY if an explicit hiring/recruiter email address appears in the search results; otherwise set it to null. NEVER guess or invent an email address.
- Infer work_mode ('remote', 'hybrid', 'onsite', or 'unknown') and employment_type ('job', 'internship', or 'unknown') from the text.""",
        ),
        ("user", "Target role: {role}\n\nSearch results:\n{raw_results}"),
    ]
)
