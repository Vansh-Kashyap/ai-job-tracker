from pydantic import BaseModel, ConfigDict
from typing import List

class UserCreate(BaseModel):
    username: str
    email:str
    password:str

class UserLogin(BaseModel):
         username: str
         password:str

class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    role: str

    model_config = ConfigDict(from_attributes=True)  

class AllUsersResponse(BaseModel):
    data: List[UserResponse]
    count: int    

    model_config = ConfigDict(from_attributes=True)  

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"            