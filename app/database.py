from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from app.config import settings


# Create the SQLAlchemy engine
# connect_args is required for SQLite to allow multi-threaded access
engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# SessionLocal is a factory that creates new database sessions
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


# Base class that all models will inherit from
class Base(DeclarativeBase):
    pass


# Dependency — used in route handlers to get a DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()