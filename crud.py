# crud.py — All database operations (Create, Read, Update, Delete)
# These functions talk directly to the database via SQLAlchemy

from sqlalchemy.orm import Session
from sqlalchemy import desc
from datetime import datetime
from typing import Optional, List

import models, schemas
from ai_risk import predict_risk


# ══════════════════════════════════════════
#  USERS
# ══════════════════════════════════════════

def create_user(db: Session, data: schemas.UserCreate) -> models.User:
    user = models.User(**data.dict())
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def get_user(db: Session, user_id: int) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.id == user_id).first()

def get_user_by_phone(db: Session, phone: str) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.phone == phone).first()

def get_users(db: Session, skip: int = 0, limit: int = 100) -> List[models.User]:
    return db.query(models.User).offset(skip).limit(limit).all()


# ══════════════════════════════════════════
#  INCIDENTS
# ══════════════════════════════════════════

def create_incident(db: Session, data: schemas.IncidentCreate) -> models.Incident:
    # Run AI risk assessment first
    risk = predict_risk(data.type.value, data.description or "")

    incident = models.Incident(
        type=data.type,
        latitude=data.latitude,
        longitude=data.longitude,
        description=data.description,
        address=data.address,
        reporter_id=data.reporter_id,
        risk_score=risk.score,
        risk_level=risk.level,
        status=models.IncidentStatus.ACTIVE,
    )
    db.add(incident)
    db.commit()
    db.refresh(incident)

    # Log first status update
    _log_update(db, incident.id, "ACTIVE", "Incident created")

    return incident


def get_incidents(
    db: Session,
    status: Optional[str] = None,
    incident_type: Optional[str] = None,
    skip: int = 0,
    limit: int = 50,
) -> List[models.Incident]:
    q = db.query(models.Incident)
    if status:
        q = q.filter(models.Incident.status == status)
    if incident_type:
        q = q.filter(models.Incident.type == incident_type)
    return q.order_by(desc(models.Incident.created_at)).offset(skip).limit(limit).all()


def get_incident(db: Session, incident_id: int) -> Optional[models.Incident]:
    return db.query(models.Incident).filter(models.Incident.id == incident_id).first()


def update_incident_status(
    db: Session,
    incident_id: int,
    data: schemas.IncidentUpdate
) -> Optional[models.Incident]:
    incident = get_incident(db, incident_id)
    if not incident:
        return None

    incident.status = data.status
    if data.status == "RESOLVED":
        incident.resolved_at = datetime.utcnow()

    db.commit()
    db.refresh(incident)

    _log_update(db, incident_id, data.status, data.message)
    return incident


def get_incident_stats(db: Session) -> dict:
    """Summary counts for the dispatch dashboard."""
    total    = db.query(models.Incident).count()
    active   = db.query(models.Incident).filter(models.Incident.status == "ACTIVE").count()
    respond  = db.query(models.Incident).filter(models.Incident.status == "RESPONDING").count()
    resolved = db.query(models.Incident).filter(models.Incident.status == "RESOLVED").count()
    return {
        "total": total,
        "active": active,
        "responding": respond,
        "resolved": resolved,
    }


# ══════════════════════════════════════════
#  RESPONDERS
# ══════════════════════════════════════════

def create_responder(db: Session, data: schemas.ResponderCreate) -> models.Responder:
    responder = models.Responder(**data.dict())
    db.add(responder)
    db.commit()
    db.refresh(responder)
    return responder


def get_responders(
    db: Session,
    status: Optional[str] = None,
    responder_type: Optional[str] = None,
) -> List[models.Responder]:
    q = db.query(models.Responder)
    if status:
        q = q.filter(models.Responder.status == status)
    if responder_type:
        q = q.filter(models.Responder.type == responder_type)
    return q.all()


def get_responder(db: Session, responder_id: int) -> Optional[models.Responder]:
    return db.query(models.Responder).filter(models.Responder.id == responder_id).first()


def update_responder_status(
    db: Session,
    responder_id: int,
    data: schemas.ResponderStatusUpdate,
) -> Optional[models.Responder]:
    responder = get_responder(db, responder_id)
    if not responder:
        return None

    responder.status = data.status
    if data.latitude:  responder.latitude  = data.latitude
    if data.longitude: responder.longitude = data.longitude

    db.commit()
    db.refresh(responder)
    return responder


# ══════════════════════════════════════════
#  ASSIGNMENTS
# ══════════════════════════════════════════

def assign_responder(
    db: Session,
    incident_id: int,
    responder_id: int,
    notes: str = None,
) -> Optional[models.Assignment]:
    # Check both exist
    incident  = get_incident(db, incident_id)
    responder = get_responder(db, responder_id)
    if not incident or not responder:
        return None

    # Avoid duplicate assignment
    existing = db.query(models.Assignment).filter(
        models.Assignment.incident_id  == incident_id,
        models.Assignment.responder_id == responder_id,
    ).first()
    if existing:
        return existing

    assignment = models.Assignment(
        incident_id=incident_id,
        responder_id=responder_id,
        notes=notes,
    )
    db.add(assignment)

    # Update incident status to RESPONDING
    incident.status = models.IncidentStatus.RESPONDING

    # Update responder status to EN_ROUTE
    responder.status = models.ResponderStatus.EN_ROUTE

    db.commit()
    db.refresh(assignment)
    _log_update(db, incident_id, "RESPONDING", f"Responder {responder.unit_name} assigned")
    return assignment


def mark_responder_arrived(db: Session, assignment_id: int) -> Optional[models.Assignment]:
    a = db.query(models.Assignment).filter(models.Assignment.id == assignment_id).first()
    if a:
        a.arrived_at = datetime.utcnow()
        a.responder.status = models.ResponderStatus.ON_SCENE
        db.commit()
        db.refresh(a)
    return a


# ══════════════════════════════════════════
#  INTERNAL HELPERS
# ══════════════════════════════════════════

def _log_update(db: Session, incident_id: int, status: str, message: str = None):
    """Internal — always call after any incident status change."""
    log = models.IncidentUpdate(
        incident_id=incident_id,
        status=status,
        message=message,
    )
    db.add(log)
    db.commit()
