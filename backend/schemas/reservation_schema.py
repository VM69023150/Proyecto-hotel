from datetime import date, datetime
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, EmailStr, Field


class ReservationBase(BaseModel):
    room_id: int
    guest_name: str = Field(..., min_length=2, max_length=150)
    guest_email: EmailStr
    guest_phone: Optional[str] = ""
    check_in: date
    check_out: date
    guests_count: int = Field(1, ge=1)
    status: str = "pendiente"
    notes: Optional[str] = ""


class ReservationCreate(ReservationBase):
    total_price: Optional[Decimal] = None


class GuestReservationCreate(BaseModel):
    room_id: int
    guest_name: Optional[str] = Field(None, max_length=150)
    guest_phone: Optional[str] = Field("", max_length=50)
    check_in: date
    check_out: date
    guests_count: int = Field(1, ge=1)
    notes: Optional[str] = ""


class ReservationUpdate(BaseModel):
    room_id: Optional[int] = None
    guest_name: Optional[str] = Field(None, min_length=2, max_length=150)
    guest_email: Optional[EmailStr] = None
    guest_phone: Optional[str] = None
    check_in: Optional[date] = None
    check_out: Optional[date] = None
    guests_count: Optional[int] = Field(None, ge=1)
    total_price: Optional[Decimal] = Field(None, gt=0)
    status: Optional[str] = None
    notes: Optional[str] = None


class ReservationResponse(ReservationBase):
    id: int
    total_price: Decimal
    created_at: datetime
    room_number: Optional[str] = None
    room_type: Optional[str] = None

    class Config:
        from_attributes = True
