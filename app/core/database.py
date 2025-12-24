from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.core.config import settings

# Create the engine interface to PostgreSQL
engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True)

# Create the SessionLocal class
# Each instance of SessionLocal will be a database session
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for our models to inherit from
Base = declarative_base()

# Dependency to use in API endpoints
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()