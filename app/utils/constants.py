from enum import Enum


class UserRole(str, Enum):
    ADMIN = "admin"
    USER = "user"

class ApplicationStatus(str, Enum):
    APPLIED = "applied"
    SCREENING = "screening"
    INTERVIEW = "interview"
    OFFERED = "offered"
    REJECTED = "rejected"
    WITHDRAWN = "withdrawn"

class SortOrder(str, Enum):
    ASC = "asc"
    DESC = "desc"   

class SortBy(str, Enum):
    COMPANY = "company"
    JOB_TITLE = "job_title"
    CREATED_AT = "created_at"    

error_messages = {
    400: "Invalid AI request.",
    401: "AI authentication failed.",
    403: "Access to the AI model denied.",
    404: "AI model not found.",
    429: "AI quota or rate limit exceeded.",
    500: "AI service temporarily unavailable.",
    503: "AI model is currently overloaded."
}