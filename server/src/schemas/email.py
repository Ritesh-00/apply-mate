from pydantic import BaseModel, EmailStr, Field


class EmailDraft(BaseModel):
    """Personalized cold outreach email drafted for a hiring contact."""

    job_id: str
    recipient_email: EmailStr
    subject: str = Field(..., min_length=3, max_length=150)
    body: str = Field(..., min_length=20)
