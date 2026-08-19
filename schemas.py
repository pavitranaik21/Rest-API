"""
schemas.py
Pydantic models used for request validation and response serialization.
"""

from pydantic import BaseModel, EmailStr, Field
from typing import Optional


# ---------- Auth ----------

class UserRegister(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6)


class UserLogin(BaseModel):
    username: str
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ---------- Items (the CRUD resource) ----------

class ItemCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = Field(default=None, max_length=500)
    price: float = Field(..., gt=0)
    quantity: int = Field(default=0, ge=0)


class ItemUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    description: Optional[str] = Field(default=None, max_length=500)
    price: Optional[float] = Field(default=None, gt=0)
    quantity: Optional[int] = Field(default=None, ge=0)


class ItemOut(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    price: float
    quantity: int
    owner: str
