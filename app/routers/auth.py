from fastapi import APIRouter, Depends
from app.schemas.user import (
    UserCreate,
    TokenResponse
)
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.database import connect_db

from app.schemas.user import (
    UserCreate,
    TokenResponse
)

from app.services.auth_service import (
    register_user,
    authenticate_user,
    generate_user_token
)
from app.dependencies.auth import get_current_user
from app.models.user import User
from app.schemas.user import UserResponse
from app.schemas.response import APIResponse


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

@router.post("/signup", response_model=TokenResponse, status_code= 200)
def signup(user: UserCreate, db: Session = Depends(connect_db)):
  user = register_user(user, db)
  return generate_user_token(user)

@router.post("/login", response_model=TokenResponse)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(connect_db)):
  user = authenticate_user(form_data.username, form_data.password, db)
  return generate_user_token(user)


@router.get(
    "/me",
    response_model=APIResponse[UserResponse]
)
def get_me(
    current_user: User = Depends(get_current_user)
):

    return {
        "status": 200,
        "message": "User details fetched successfully",
        "data": current_user
    }

