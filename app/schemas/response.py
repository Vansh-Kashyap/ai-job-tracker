from typing import Generic, TypeVar
from pydantic import BaseModel

T = TypeVar("T")


class APIResponse(BaseModel, Generic[T]):
    status: int = 200
    message: str
    data: T
    


class ListResponse(BaseModel, Generic[T]):
    status: int = 200
    message: str
    data: list[T]
    count: int
    total: int = None
