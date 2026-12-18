from pydantic import BaseModel, Field

class ChatRequest(BaseModel):
    prompt: str

class Candidate(BaseModel):
    name: str
    professional_summary: str
    technical_skills: list[str]
    experience: int
    strengths: list[str]
    weeknesses: list[str]
    recommendations: list[str]
    resume_score: int = Field(ge=0, le=100)

    
