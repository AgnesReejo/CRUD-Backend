from pydantic import BaseModel, EmailStr
from datetime import datetime
from app.models.user import RoleEnum


# ─── Request Schemas (what the API accepts) ───────────────────────────────────

class UserRegister(BaseModel):
    """Used for POST /auth/register"""
    email: EmailStr
    username: str
    password: str
    role: RoleEnum = RoleEnum.user


# ─── Response Schemas (what the API returns) ──────────────────────────────────

class UserResponse(BaseModel):
    """Returned after register and in GET /auth/me"""
    id: int
    email: str
    username: str
    role: RoleEnum
    created_at: datetime

    model_config = {"from_attributes": True}


# ─── Token Schemas ────────────────────────────────────────────────────────────

class Token(BaseModel):
    """Returned after successful login"""
    access_token: str
    token_type: str


class TokenData(BaseModel):
    """Data extracted from a decoded JWT"""
    user_id: int
    role: RoleEnum