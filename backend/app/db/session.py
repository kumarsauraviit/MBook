from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import settings
from sqlalchemy.engine import make_url
from app.db.base import Base
from app.models.user import User
url = make_url(settings.DATABASE_URL)
engine=create_engine(
    settings.DATABASE_URL,

    pool_pre_ping=True,

    pool_size=20,

    max_overflow=30,

    pool_timeout=10,

    pool_recycle=1800
)
SessionLocal=sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False
)

print("Registered tables:", Base.metadata.tables.keys())
 
def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()
