from fastapi import FastAPI
from app.database import Base, engine
from app.models.user import User
from app.routers import users, auth, application, ai
from app.models.application import Application




Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Job Application Tracker",
    description="API for managing job applications",
    version="1.0.0"
)
app.include_router(users.router)
app.include_router(auth.router)
app.include_router(application.router)
app.include_router(ai.router)

@app.get("/")
def home():
    return {
        "message": "Welcome to Job Application Tracker",
        "status": "success"
    }