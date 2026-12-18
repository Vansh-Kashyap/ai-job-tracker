from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from app.database import connect_db
from app.models.user import User
from app.schemas.user import UserResponse
from app.schemas.response import APIResponse, ListResponse
from app.dependencies.auth import require_roles
from app.utils.constants import UserRole
from app.dependencies.auth import get_current_user


router = APIRouter(
    prefix="/users",
    tags=["Users"],
    dependencies=[Depends(require_roles(UserRole.ADMIN))]
)


@router.get("/", response_model=ListResponse[UserResponse])
def get_users(db: Session = Depends(connect_db)):

    users = db.query(User).all()

    return {
        "status": 200,
        "message": "Users fetched successfully",
        "data": users,
        "count": len(users)
    }


@router.get("/{id}", response_model=APIResponse[UserResponse])
def get_user(id: int, db: Session = Depends(connect_db)):

    user = db.get(User, id)

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User Not Found"
        )

    return {
        "status": 200,
        "message": f"User {id} fetched",
        "data": user
    }

@router.delete("/{id}",response_model=APIResponse[UserResponse])
def delete_user(id:int, db:Session=Depends(connect_db), current_user: User = Depends(get_current_user)):
    user = db.get(User, id)
    if not user:
        raise HTTPException(status_code=404, detail="User not Found")
    if user.id == current_user.id:
        raise HTTPException(status_code=403, detail="You can't delete your own user!!")
    user_data = UserResponse.model_validate(user)
    db.delete(user)
    db.commit()

    return {
        "status": 200,
        "message":f"{user_data.username} has been deleted succesfully",
        "data": user_data
    }