from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

SQLALCHEMY_DATABASE_URL = "postgresql://postgres:%4069023150@localhost:5432/dbhotel"

engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base() #me permite la conexion entre clases y tablas, nos permite ver si una clase padre esta heredada

def get_bd():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()