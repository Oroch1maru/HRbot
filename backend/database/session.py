from __future__ import annotations

import os
from pathlib import Path
from typing import Generator

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

# Load environment variables from .env (fail fast if missing)
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

DB_HOST: str = os.environ["DB_HOST"]
DB_PORT: str = os.environ["DB_PORT"]
DB_NAME: str = os.environ["DB_NAME"]
DB_USER: str = os.environ["DB_USER"]
DB_PASSWORD: str = os.environ["DB_PASSWORD"]

# Synchronous SQLAlchemy database URL
DATABASE_URL: str = (
    f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

# Synchronous engine with connection pooling
engine: Engine = create_engine(
    DATABASE_URL,
    pool_size=10,        # persistent connections
    max_overflow=20,     # temporary overflow connections
    pool_pre_ping=True,  # validate connection before use
)

# Session factory (creates new Session instances)
SessionLocal: sessionmaker = sessionmaker(
    bind=engine,
    class_=Session,
    expire_on_commit=False,  # keep ORM objects usable after commit
)

# Dependency / context-managed session provider
def get_session() -> Generator[Session, None, None]:
    """
    Provides one Session per request.
    Ensures rollback on error and proper cleanup.
    """
    with SessionLocal() as session:
        try:
            yield session
        except Exception:
            # Roll back failed transaction to avoid broken session state
            session.rollback()
            raise
