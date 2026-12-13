from sqlalchemy import Column, Integer, String, Numeric, Text, DateTime
from sqlalchemy.dialects.postgresql import JSON
from sqlalchemy.sql import func
from db.database import Base

class Room(Base):
    __tablename__ = "rooms"

    id= Column(Integer, primary_key=True, index=True, autoincrement=True)
    room_number= Column(String(20), unique=True, index=True, nullable=False)
    type = Column(String(50), nullable=False)
    description = Column(Text, nullable=True, default="")
    price_per_night = Column(Numeric(10,2), nullable=False)
    capacity = Column(Integer, nullable=False, default=2)
    amenities = Column(JSON, nullable=False, default=list)
    status = Column(String(30), nullable=False, default="disponible")
    images = Column(JSON, nullable=False, default=list)

    #Auditoria
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    update_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    created_by = Column(String(150), nullable=False)
    updated_by = Column(String(150), nullable=False)