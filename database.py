# database.py — DB connection, session, and base model
# Supports SQLite (dev) and PostgreSQL (production)

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

load_dotenv()

# ── Switch between SQLite (local dev) and PostgreSQL (production) ──
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./erca.db"          # default: local SQLite file
    # Production example:
    # "postgresql://user:password@localhost:5432/erca_db"
)

# SQLite needs this extra flag; PostgreSQL does not
connect_args = {"check_same_thread": False} if "sqlite" in DATABASE_URL else {}

engine = create_engine(DATABASE_URL, connect_args=connect_args)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """FastAPI dependency — provides a DB session per request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
