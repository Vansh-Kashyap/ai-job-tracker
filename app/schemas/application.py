from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional
from app.utils.constants import ApplicationStatus

class ApplicationCreate(BaseModel):
    company: str
    job_title: str
    job_url: Optional[str] = None
    location: Optional[str] = None
    notes: Optional[str] = None
    status:ApplicationStatus = ApplicationStatus.APPLIED


class ApplicationResponse(BaseModel):
        company: str
        job_title: str
        location:Optional[str] = None
        status:ApplicationStatus
        notes:Optional[str] = None
        user_id:int
        job_url: Optional[str] = None
        created_at:datetime
        id: int

        model_config = ConfigDict(from_attributes=True)

class ApplicationUpdate(BaseModel):
    company: str
    job_title: str
    job_url: Optional[str] = None
    location: Optional[str] = None
    notes: Optional[str] = None
    status:ApplicationStatus = ApplicationStatus.APPLIED   

class ApplicationStatistics(BaseModel):
     total: int
     applied: int
     screening:int
     interview:int
     offered:int
     rejected:int
     withdrawn:int




