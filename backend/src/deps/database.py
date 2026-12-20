from typing import Annotated

from fastapi import Depends
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from src.config.env import DB_URL

engine = create_engine(url=DB_URL, echo=True, pool_recycle=3600)

SessionLocal = sessionmaker(autoflush=False, bind=engine)

# Dependency =============================


def get_db_session():  # type: ignore
    session: Session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


DBSessionDependency = Annotated[Session, Depends(get_db_session)]

# ==========================================
