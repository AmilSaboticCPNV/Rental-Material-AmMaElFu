from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from core.sql import Base

engine = create_engine("sqlite:///materia.db")

SessionLocal = sessionmaker(bind=engine)

def create_tables():
    Base.metadata.create_all(engine)