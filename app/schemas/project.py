from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from app.models.project import StatusEnum


# ─── Nested Schema ────────────────────────────────────────────────────────────

class ProjectOwner(BaseModel):
    """Minimal owner info embedded inside project responses"""
    id: int
    username: str

    model_config = {"from_attributes": True}


# ─── Request Schemas (what the API accepts) ───────────────────────────────────

class ProjectCreate(BaseModel):
    """Used for POST /api/v1/projects"""
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None


class ProjectUpdate(BaseModel):
    """Used for PUT /api/v1/projects/{id} — all fields optional"""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    status: Optional[StatusEnum] = None


# ─── Response Schemas (what the API returns) ──────────────────────────────────

class ProjectResponse(BaseModel):
    """Returned for all project endpoints"""
    id: int
    title: str
    description: Optional[str]
    status: StatusEnum
    owner: ProjectOwner
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}