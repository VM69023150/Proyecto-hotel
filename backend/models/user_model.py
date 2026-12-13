from sqlalchemy import Column, Integer, String, Boolean
from db.database import Base

class User(Base):
    __tablename__= "users"

    id= Column(Integer, primary_key=True, index=True, autoincrement=True)
    names= Column(String(100), nullable=True)
    surname= Column(String(100), nullable=True)
    document_type= Column(String(20), nullable=True)
    document_number= Column(String(50), unique=True, index=True, nullable=True)
    email= Column(String(150), unique=True, index=True, nullable=False)
    role= Column(String(20), nullable=False, default="guest")
    disabled= Column(Boolean, nullable=False, default=False)
    password = Column(String(255), nullable=True)