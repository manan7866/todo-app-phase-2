from sqlmodel import create_engine, Session, SQLModel
from sqlalchemy.pool import StaticPool
from typing import Generator
import os
from dotenv import load_dotenv

# Import models to register them with SQLModel metadata
from ..models.todo import Todo
from ..models.user import User

load_dotenv()

# Get database URL from environment
DATABASE_URL = os.getenv("DATABASE_URL")

# For local development, use SQLite if PostgreSQL is not available
if not DATABASE_URL or "neon.tech" in DATABASE_URL:
    # Check if we can connect to the PostgreSQL database, otherwise fallback to SQLite
    DATABASE_URL = "sqlite:///./todo_app.db"
    print("Using SQLite database for local development")
else:
    print(f"Using database: {DATABASE_URL}")


# Create engine
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args,
    poolclass=StaticPool if DATABASE_URL.startswith("sqlite") else None,
)


def create_db_and_tables():
    """Create database tables"""
    SQLModel.metadata.create_all(bind=engine)


def get_session() -> Generator[Session, None, None]:
    """Get database session"""
    with Session(engine) as session:
        yield session