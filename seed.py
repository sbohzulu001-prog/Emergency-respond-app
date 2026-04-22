# seed.py — Populate database with test data
# Run: python seed.py

from database import SessionLocal, engine
import models, crud, schemas

models.Base.metadata.create_all(bind=engine)

db = SessionLocal()

print("🌱 Seeding database...")

# ── Create test users ──
users = [
    schemas.UserCreate(name="Sipho Dlamini",    phone="0821111111", role="citizen"),
    schemas.UserCreate(name="Nomvula Nkosi",    phone="0822222222", role="dispatcher"),
    schemas.UserCreate(name="Bongani Zulu",     phone="0823333333", role="responder"),
    schemas.UserCreate(name="Thandi Mthembu",  phone="0824444444", role="responder"),
]

created_users = []
for u in users:
    existing = crud.get_user_by_phone(db, u.phone)
    if not existing:
        created_users.append(crud.create_user(db, u))
        print(f"  ✓ User: {u.name} ({u.role})")
    else:
        created_users.append(existing)
        print(f"  → User already exists: {u.name}")

# ── Create responder units ──
responders_data = [
    schemas.ResponderCreate(unit_name="Unit Alpha",   type="FIRE",    latitude=-29.850, longitude=30.980),
    schemas.ResponderCreate(unit_name="Unit Bravo",   type="MEDICAL", latitude=-29.860, longitude=30.970),
    schemas.ResponderCreate(unit_name="Unit Charlie", type="POLICE",  latitude=-29.870, longitude=30.990),
    schemas.ResponderCreate(unit_name="Unit Delta",   type="FIRE",    latitude=-29.855, longitude=30.985),
]

created_responders = []
for r in responders_data:
    resp = crud.create_responder(db, r)
    created_responders.append(resp)
    print(f"  ✓ Responder: {r.unit_name} ({r.type})")

# ── Create sample incidents ──
incidents_data = [
    schemas.IncidentCreate(
        type="FIRE",
        latitude=-29.8587, longitude=30.9832,
        description="House fire, two children may be trapped inside",
        address="14 Bhekinhlanhla Rd, Umlazi",
        reporter_id=created_users[0].id,
    ),
    schemas.IncidentCreate(
        type="MEDICAL",
        latitude=-29.8641, longitude=30.9711,
        description="Elderly man unconscious on the street",
        address="KwaMashu Highway near Section K",
        reporter_id=created_users[0].id,
    ),
    schemas.IncidentCreate(
        type="ACCIDENT",
        latitude=-29.8520, longitude=30.9950,
        description="Two vehicles, serious injuries",
        address="N2 Southbound, near Amanzimtoti offramp",
    ),
]

created_incidents = []
for i in incidents_data:
    inc = crud.create_incident(db, i)
    created_incidents.append(inc)
    print(f"  ✓ Incident: {i.type} | Risk: {inc.risk_score} ({inc.risk_level})")

# ── Assign a responder ──
if created_incidents and created_responders:
    assignment = crud.assign_responder(
        db,
        incident_id=created_incidents[0].id,
        responder_id=created_responders[0].id,
    )
    print(f"  ✓ Assigned {created_responders[0].unit_name} → Incident #{created_incidents[0].id}")

db.close()
print("\n✅ Database seeded successfully!")
print("   Run: python main.py")
print("   Then open: http://localhost:8000/docs")
