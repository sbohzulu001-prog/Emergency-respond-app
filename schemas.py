# schemas.py — Pydantic models (request validation + response shapes)

from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime
from models import IncidentType, IncidentStatus, ResponderType, ResponderStatus


# ── User Schemas ──────────────────────────────────

class UserCreate(BaseModel):
    name:  str
    phone: str
    email: Optional[str] = None
    role:  str = "citizen"

class UserOut(BaseModel):
    id:         int
    name:       str
    phone:      str
    role:       str
    is_active:  bool
    created_at: datetime

    class Config:
        from_attributes = True


# ── Incident Schemas ──────────────────────────────

class IncidentCreate(BaseModel):
    type:        IncidentType
    latitude:    float
    longitude:   float
    description: Optional[str] = ""
    address:     Optional[str] = None
    reporter_id: Optional[int] = None

class IncidentUpdate(BaseModel):
    status:  IncidentStatus
    message: Optional[str] = None

class IncidentOut(BaseModel):
    id:          int
    type:        str
    status:      str
    description: Optional[str]
    latitude:    float
    longitude:   float
    address:     Optional[str]
    risk_score:  int
    risk_level:  str
    created_at:  datetime
    updated_at:  Optional[datetime]

    class Config:
        from_attributes = True

class IncidentDetail(IncidentOut):
    """Full incident with assignments and update history."""
    assignments: List[dict] = []
    updates:     List[dict] = []


# ── Responder Schemas ─────────────────────────────

class ResponderCreate(BaseModel):
    unit_name: str
    type:      ResponderType
    user_id:   Optional[int] = None
    latitude:  Optional[float] = None
    longitude: Optional[float] = None

class ResponderStatusUpdate(BaseModel):
    status:    ResponderStatus
    latitude:  Optional[float] = None   # live GPS update
    longitude: Optional[float] = None

class ResponderOut(BaseModel):
    id:        int
    unit_name: str
    type:      str
    status:    str
    latitude:  Optional[float]
    longitude: Optional[float]

    class Config:
        from_attributes = True


# ── Assignment Schemas ────────────────────────────

class AssignmentCreate(BaseModel):
    incident_id:  int
    responder_id: int
    notes:        Optional[str] = None

class AssignmentOut(BaseModel):
    id:           int
    incident_id:  int
    responder_id: int
    assigned_at:  datetime
    arrived_at:   Optional[datetime]
    completed_at: Optional[datetime]

    class Config:
        from_attributes = True


# ── AI Risk Response ──────────────────────────────

class RiskAssessment(BaseModel):
    score:       int        # 0–100
    level:       str        # LOW | MEDIUM | HIGH | CRITICAL
    factors:     List[str]  # reasons for the score
    recommended_units: int  # how many responders to send
