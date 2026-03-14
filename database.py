"""
Database setup - just SQLite, nothing fancy.
Database file lives right next to the app as 'database.db'.
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = "sqlite:///./database.db"

# check_same_thread=False - SQLite needs this when multiple threads
# are hitting it (like with FastAPI)
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """
    FastAPI dependency - gives us a DB session per request.
    Handles cleanup automatically so we don't leak connections.
    Just add `db: Session = Depends(get_db)` to your endpoint.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """
    Create all the tables on startup if they don't exist.
    SQLAlchemy handles this - safe to call multiple times.
    """
    Base.metadata.create_all(bind=engine)
