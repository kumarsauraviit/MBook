from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import settings
from sqlalchemy.engine import make_url
from app.db.base import Base
from app.models.user import User
url = make_url(settings.DATABASE_URL)
engine=create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True
)
SessionLocal=sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False
)


Base.metadata.create_all(bind=engine)
print("Registered tables:", Base.metadata.tables.keys())
 
def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()
