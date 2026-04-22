# main.py — FastAPI application entry point
# All routes, WebSocket, startup/shutdown

from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi import FastAPI, HTTPException, Depends, WebSocket, WebSocketDisconnect, Query
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import Optional, List
import json, asyncio

import models, schemas, crud
from database import engine, get_db
from ai_risk import predict_risk

# ── Create all tables on startup ──
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="ERCA — Emergency Response Coordination API",
    description="Backend for the Emergency Response Coordination mobile app",
    version="1.0.0",
    docs_url="/docs",       # Swagger UI → http://localhost:8000/docs
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],    # Lock this down in production
    allow_methods=["*"],
    allow_headers=["*"],
)


# ══════════════════════════════════════════
#  WebSocket Manager (real-time dispatch)
# ══════════════════════════════════════════
class ConnectionManager:
    def __init__(self):
        self.connections: List[WebSocket] = []

    async def connect(self, ws: WebSocket):
        await ws.accept()
        self.connections.append(ws)
        print(f"[WS] Client connected. Total: {len(self.connections)}")

    def disconnect(self, ws: WebSocket):
        self.connections.remove(ws)
        print(f"[WS] Client disconnected. Total: {len(self.connections)}")

    async def broadcast(self, event: str, data: dict):
        message = json.dumps({"event": event, "data": data})
        dead = []
        for ws in self.connections:
            try:
                await ws.send_text(message)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.connections.remove(ws)

ws_manager = ConnectionManager()


# ══════════════════════════════════════════
#  HEALTH CHECK
# ══════════════════════════════════════════
@app.get("/", tags=["Health"])
def root():
    return {"status": "ok", "app": "ERCA API", "version": "1.0.0"}


@app.get("/app", include_in_schema=False)
def serve_app():
    return FileResponse("app.html")

@app.get("/health", tags=["Health"])
def health(db: Session = Depends(get_db)):
    try:
        db.execute(models.User.__table__.select().limit(1))
        return {"status": "ok", "database": "connected"}
    except Exception as e:
        return {"status": "error", "database": str(e)}


# ══════════════════════════════════════════
#  USERS
# ══════════════════════════════════════════
@app.post("/users", response_model=schemas.UserOut, tags=["Users"])
def register_user(data: schemas.UserCreate, db: Session = Depends(get_db)):
    """Register a new citizen, dispatcher, or responder."""
    existing = crud.get_user_by_phone(db, data.phone)
    if existing:
        raise HTTPException(status_code=400, detail="Phone number already registered")
    return crud.create_user(db, data)

@app.get("/users/{user_id}", response_model=schemas.UserOut, tags=["Users"])
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = crud.get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


# ══════════════════════════════════════════
#  INCIDENTS
# ══════════════════════════════════════════
@app.post("/incidents", response_model=schemas.IncidentOut, status_code=201, tags=["Incidents"])
async def report_incident(data: schemas.IncidentCreate, db: Session = Depends(get_db)):
    """
    Citizen submits an emergency alert from the mobile app.
    AI risk score is calculated automatically.
    """
    incident = crud.create_incident(db, data)

    # Broadcast to all connected dispatch dashboards
    await ws_manager.broadcast("NEW_INCIDENT", {
        "id":         incident.id,
        "type":       incident.type.value,
        "risk_score": incident.risk_score,
        "risk_level": incident.risk_level,
        "latitude":   incident.latitude,
        "longitude":  incident.longitude,
        "status":     incident.status.value,
    })

    return incident

@app.get("/app", include_in_schema=False)
def serve_app():
    return FileResponse("app.html")

@app.get("/incidents", response_model=List[schemas.IncidentOut], tags=["Incidents"])
def list_incidents(
    status: Optional[str] = Query(None, description="Filter by status"),
    type:   Optional[str] = Query(None, description="Filter by incident type"),
    skip:   int = 0,
    limit:  int = 50,
    db: Session = Depends(get_db),
):
    """Dispatch dashboard: list all incidents with optional filters."""
    return crud.get_incidents(db, status=status, incident_type=type, skip=skip, limit=limit)


@app.get("/incidents/stats/summary", tags=["Incidents"])
def incident_stats(db: Session = Depends(get_db)):
    """Dashboard stat counts: active, responding, resolved."""
    return crud.get_incident_stats(db)


@app.get("/incidents/{incident_id}", response_model=schemas.IncidentOut, tags=["Incidents"])
def get_incident(incident_id: int, db: Session = Depends(get_db)):
    inc = crud.get_incident(db, incident_id)
    if not inc:
        raise HTTPException(status_code=404, detail="Incident not found")
    return inc


@app.patch("/incidents/{incident_id}/status", response_model=schemas.IncidentOut, tags=["Incidents"])
async def update_incident(
    incident_id: int,
    data: schemas.IncidentUpdate,
    db: Session = Depends(get_db),
):
    """Dispatcher updates incident status (RESPONDING / RESOLVED etc.)"""
    inc = crud.update_incident_status(db, incident_id, data)
    if not inc:
        raise HTTPException(status_code=404, detail="Incident not found")

    await ws_manager.broadcast("INCIDENT_UPDATED", {
        "id": inc.id, "status": inc.status.value
    })
    return inc


@app.post("/incidents/{incident_id}/assign/{responder_id}", tags=["Incidents"])
async def assign_responder(
    incident_id: int,
    responder_id: int,
    db: Session = Depends(get_db),
):
    """Dispatcher assigns a responder unit to an incident."""
    assignment = crud.assign_responder(db, incident_id, responder_id)
    if not assignment:
        raise HTTPException(status_code=404, detail="Incident or responder not found")

    await ws_manager.broadcast("RESPONDER_ASSIGNED", {
        "incident_id":  incident_id,
        "responder_id": responder_id,
    })
    return {"success": True, "assignment_id": assignment.id}


# ══════════════════════════════════════════
#  RESPONDERS
# ══════════════════════════════════════════
@app.post("/responders", response_model=schemas.ResponderOut, tags=["Responders"])
def create_responder(data: schemas.ResponderCreate, db: Session = Depends(get_db)):
    """Register a new response unit."""
    return crud.create_responder(db, data)


@app.get("/responders", response_model=List[schemas.ResponderOut], tags=["Responders"])
def list_responders(
    status: Optional[str] = None,
    type:   Optional[str] = None,
    db: Session = Depends(get_db),
):
    """List all responders, optionally filtered by status or type."""
    return crud.get_responders(db, status=status, responder_type=type)


@app.patch("/responders/{responder_id}/status", response_model=schemas.ResponderOut, tags=["Responders"])
async def update_responder_status(
    responder_id: int,
    data: schemas.ResponderStatusUpdate,
    db: Session = Depends(get_db),
):
    """Responder updates their own status + live GPS location."""
    resp = crud.update_responder_status(db, responder_id, data)
    if not resp:
        raise HTTPException(status_code=404, detail="Responder not found")

    await ws_manager.broadcast("RESPONDER_STATUS", {
        "id": resp.id, "status": resp.status.value,
        "lat": resp.latitude, "lng": resp.longitude,
    })
    return resp


# ══════════════════════════════════════════
#  AI RISK
# ══════════════════════════════════════════
@app.post("/ai/risk", response_model=schemas.RiskAssessment, tags=["AI"])
def assess_risk(incident_type: str, description: str = ""):
    """Standalone AI risk scoring endpoint."""
    return predict_risk(incident_type.upper(), description)


# ══════════════════════════════════════════
#  WEBSOCKET — real-time dispatch feed
# ══════════════════════════════════════════
@app.websocket("/ws/dispatch")
async def websocket_dispatch(websocket: WebSocket):
    """
    Connect to this from the dispatch dashboard.
    Receives real-time events: NEW_INCIDENT, INCIDENT_UPDATED, RESPONDER_ASSIGNED
    """
    await ws_manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()   # keep-alive ping
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)


# ══════════════════════════════════════════
#  ENTRY POINT
# ══════════════════════════════════════════
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
