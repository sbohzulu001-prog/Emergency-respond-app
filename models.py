# models.py — SQLAlchemy ORM models (these become your database tables)

from sqlalchemy import (
    Column, Integer, String, Float, Boolean,
    DateTime, ForeignKey, Text, Enum
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from database import Base


# ── Enums (controlled values for status fields) ──

class IncidentType(str, enum.Enum):
    FIRE     = "FIRE"
    MEDICAL  = "MEDICAL"
    FLOOD    = "FLOOD"
    CRIME    = "CRIME"
    ACCIDENT = "ACCIDENT"
    OTHER    = "OTHER"

class IncidentStatus(str, enum.Enum):
    ACTIVE     = "ACTIVE"
    RESPONDING = "RESPONDING"
    RESOLVED   = "RESOLVED"
    CANCELLED  = "CANCELLED"

class ResponderType(str, enum.Enum):
    FIRE    = "FIRE"
    MEDICAL = "MEDICAL"
    POLICE  = "POLICE"

class ResponderStatus(str, enum.Enum):
    STANDBY   = "STANDBY"
    EN_ROUTE  = "EN_ROUTE"
    ON_SCENE  = "ON_SCENE"
    COMPLETE  = "COMPLETE"
    OFF_DUTY  = "OFF_DUTY"


# ════════════════════════════════════════════
#  TABLE 1: users
#  Stores citizens, dispatchers, responders
# ════════════════════════════════════════════
class User(Base):
    __tablename__ = "users"

    id         = Column(Integer, primary_key=True, index=True)
    name       = Column(String(100), nullable=False)
    phone      = Column(String(20), unique=True, index=True)
    email      = Column(String(150), unique=True, index=True, nullable=True)
    role       = Column(String(20), default="citizen")   # citizen | dispatcher | responder | admin
    is_active  = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    incidents  = relationship("Incident", back_populates="reporter")
    responder  = relationship("Responder", back_populates="user", uselist=False)


# ════════════════════════════════════════════
#  TABLE 2: incidents
#  Every emergency report goes here
# ════════════════════════════════════════════
class Incident(Base):
    __tablename__ = "incidents"

    id          = Column(Integer, primary_key=True, index=True)
    type        = Column(Enum(IncidentType), nullable=False)
    status      = Column(Enum(IncidentStatus), default=IncidentStatus.ACTIVE)
    description = Column(Text, nullable=True)

    # Location
    latitude    = Column(Float, nullable=False)
    longitude   = Column(Float, nullable=False)
    address     = Column(String(255), nullable=True)

    # AI Risk
    risk_score  = Column(Integer, default=0)   # 0–100
    risk_level  = Column(String(10), default="LOW")  # LOW | MEDIUM | HIGH | CRITICAL

    # Who reported it
    reporter_id = Column(Integer, ForeignKey("users.id"), nullable=True)

    # Timestamps
    created_at  = Column(DateTime(timezone=True), server_default=func.now())
    updated_at  = Column(DateTime(timezone=True), onupdate=func.now())
    resolved_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    reporter    = relationship("User", back_populates="incidents")
    assignments = relationship("Assignment", back_populates="incident")
    updates     = relationship("IncidentUpdate", back_populates="incident")


# ════════════════════════════════════════════
#  TABLE 3: responders
#  Emergency response units / personnel
# ════════════════════════════════════════════
class Responder(Base):
    __tablename__ = "responders"

    id          = Column(Integer, primary_key=True, index=True)
    unit_name   = Column(String(100), nullable=False)    # e.g. "Unit Alpha"
    type        = Column(Enum(ResponderType), nullable=False)
    status      = Column(Enum(ResponderStatus), default=ResponderStatus.STANDBY)

    # Live GPS location
    latitude    = Column(Float, nullable=True)
    longitude   = Column(Float, nullable=True)

    # Linked user account
    user_id     = Column(Integer, ForeignKey("users.id"), unique=True, nullable=True)

    created_at  = Column(DateTime(timezone=True), server_default=func.now())
    updated_at  = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    user        = relationship("User", back_populates="responder")
    assignments = relationship("Assignment", back_populates="responder")


# ════════════════════════════════════════════
#  TABLE 4: assignments
#  Links a responder to an incident (many-to-many join table)
# ════════════════════════════════════════════
class Assignment(Base):
    __tablename__ = "assignments"

    id           = Column(Integer, primary_key=True, index=True)
    incident_id  = Column(Integer, ForeignKey("incidents.id"), nullable=False)
    responder_id = Column(Integer, ForeignKey("responders.id"), nullable=False)
    assigned_at  = Column(DateTime(timezone=True), server_default=func.now())
    arrived_at   = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    notes        = Column(Text, nullable=True)

    # Relationships
    incident     = relationship("Incident", back_populates="assignments")
    responder    = relationship("Responder", back_populates="assignments")


# ════════════════════════════════════════════
#  TABLE 5: incident_updates
#  Audit log — every status change recorded
# ════════════════════════════════════════════
class IncidentUpdate(Base):
    __tablename__ = "incident_updates"

    id          = Column(Integer, primary_key=True, index=True)
    incident_id = Column(Integer, ForeignKey("incidents.id"), nullable=False)
    status      = Column(String(20), nullable=False)
    message     = Column(Text, nullable=True)
    updated_by  = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at  = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    incident    = relationship("Incident", back_populates="updates")
