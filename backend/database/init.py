from __future__ import annotations

from sqlalchemy import text

from database.engine import get_engine
from database.base import Base

import database.models

def init_db(create_tables: bool = True) -> None:
    engine = get_engine()

    # init pgvector
    with engine.connect() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        conn.commit()

    # init tables
    if create_tables:
        print("tables:", list(Base.metadata.tables.keys()))
        Base.metadata.create_all(bind=engine)