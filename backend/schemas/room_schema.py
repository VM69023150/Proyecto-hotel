from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from decimal import Decimal

class RoomBase(BaseModel):
    room_number: str = Field(..., min_length=1, max_length=20)
    type: str = Field(..., min_length=1, max_length=50)
    description: Optional[str] = ""
    price_per_night: Decimal = Field(...,gt=0)
    capacity: int = Field(...,gt=0)
    amenities: List[str] = []
    status: str = "disponible"
    images: List[str] = []

class RoomCreate(RoomBase):
    pass

class RoomUpdate(BaseModel):
    room_number: Optional[str]= Field(None, min_length=1, max_length=20)
    type: Optional[str] = Field(None, min_length=1, max_length=50)
    description: Optional[str] = None
    price_per_night: Optional[Decimal] = Field(None, gt=0)
    capacity: Optional[int] = Field(None, gt=1)
    amenities: Optional[list[str]] = None
    status: Optional[str] = None
    images: Optional[list[str]] = None

class RoomResponse(RoomBase):
    id: int
    created_at: datetime
    update_at: datetime
    created_by: str
    updated_by: str

    class Config:
        from_attributes = True #Activa el modo ORN de JSON a Dict