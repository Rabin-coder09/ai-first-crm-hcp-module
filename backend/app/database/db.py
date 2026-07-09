from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.config import settings

# Engine: the core interface to the database
engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True)

# SessionLocal: each instance is a database session/transaction
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base: all ORM models inherit from this
Base = declarative_base()


def get_db():
    """
    FastAPI dependency that yields a database session
    and guarantees it's closed after the request finishes.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()