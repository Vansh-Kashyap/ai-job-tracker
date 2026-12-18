import os
from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")

if not SECRET_KEY:
    raise RuntimeError("SECRET_KEY is not configured")

ALGORITHM = os.getenv("ALGORITHM", "HS256")

ACCESS_TOKEN_EXPIRY_MINUTES = int(
    os.getenv("ACCESS_TOKEN_EXPIRY_MINUTES", "30")
)

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./job_tracker.db"
)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL")