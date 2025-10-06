from functools import lru_cache
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import get_settings

def _get_db_url():
    settings = get_settings()
    if settings.TESTING and settings.TEST_DATABASE_URL:
        return settings.TEST_DATABASE_URL
    return settings.DATABASE_URL

@lru_cache(maxsize=1)
def get_engine():
    return create_engine(str(_get_db_url()), pool_pre_ping=True)

@lru_cache(maxsize=1)
def get_sessionmaker():
    return sessionmaker(autoflush=False,
                        expire_on_commit=False,
                        bind=get_engine(),
                        )

def get_db():
    SessionLocal = get_sessionmaker()
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()