"""Create all database tables"""
from database.base import Base
from database.engine import get_engine
from sqlalchemy import text

# Import all models to register them with Base
from database.models.user import User
from database.models.user_session import UserSession
from database.models.document import Document
from database.models.chunk import Chunk

def create_tables():
    engine = get_engine()
    
    # First, create pgvector extension
    print("Creating pgvector extension...")
    with engine.connect() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        conn.commit()
    print("✅ pgvector extension created")
    
    # Then create all tables
    print("Creating all tables...")
    Base.metadata.create_all(bind=engine)
    print("✅ All tables created successfully!")

if __name__ == "__main__":
    create_tables()
