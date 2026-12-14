from datetime import date
from decimal import Decimal
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from db.database import get_bd
from dependencies.auth_dependencies import get_current_user, require_Admin
from models.reservation_model import Reservation
from models.room_model import Room
from models.user_model import User
from schemas.reservation_schema import (
    GuestReservationCreate,
    ReservationCreate,
    ReservationResponse,
    ReservationUpdate,
)

router = APIRouter(
    prefix="/reservations",
    tags=["reservations"],
)


def _serialize_reservation(reservation: Reservation) -> ReservationResponse:
    return ReservationResponse(
        id=reservation.id,
        room_id=reservation.room_id,
        guest_name=reservation.guest_name,
        guest_email=reservation.guest_email,
        guest_phone=reservation.guest_phone or "",
        check_in=reservation.check_in,
        check_out=reservation.check_out,
        guests_count=reservation.guests_count,
        total_price=reservation.total_price,
        status=reservation.status,
        notes=reservation.notes or "",
        created_at=reservation.created_at,
        room_number=reservation.room.room_number if reservation.room else None,
        room_type=reservation.room.type if reservation.room else None,
    )


@router.get("/me", response_model=List[ReservationResponse])
def list_my_reservations(
    db: Session = Depends(get_bd),
    current_user: User = Depends(get_current_user),
):
    rows = (
        db.query(Reservation)
        .options(joinedload(Reservation.room))
        .filter(Reservation.guest_email == current_user.email)
        .order_by(Reservation.created_at.desc())
        .all()
    )
    return [_serialize_reservation(r) for r in rows]


@router.post("/book", response_model=ReservationResponse, status_code=status.HTTP_201_CREATED)
def book_room_as_guest(
    data: GuestReservationCreate,
    db: Session = Depends(get_bd),
    current_user: User = Depends(get_current_user),
):
    if data.check_in < date.today():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La fecha de entrada no puede ser anterior a hoy",
        )
    if data.check_out <= data.check_in:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La fecha de salida debe ser posterior a la fecha de entrada",
        )

    room = db.query(Room).filter(Room.id == data.room_id).first()
    if not room:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Habitación no encontrada",
        )

    if room.status != "disponible":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Esta habitación no se encuentra disponible para reserva en este momento",
        )

    if data.guests_count > room.capacity:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"La capacidad máxima de esta habitación es de {room.capacity} personas",
        )

    overlapping = (
        db.query(Reservation)
        .filter(
            Reservation.room_id == data.room_id,
            Reservation.status.in_(["pendiente", "confirmada"]),
            Reservation.check_in < data.check_out,
            Reservation.check_out > data.check_in,
        )
        .first()
    )
    if overlapping:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La habitación ya tiene una reserva activa en las fechas seleccionadas",
        )

    full_name = f"{current_user.names or ''} {current_user.surname or ''}".strip()
    guest_name = (data.guest_name or "").strip() or full_name or current_user.email
    nights = (data.check_out - data.check_in).days
    total_price = Decimal(room.price_per_night) * nights

    reservation = Reservation(
        room_id=room.id,
        guest_name=guest_name,
        guest_email=current_user.email,
        guest_phone=(data.guest_phone or "").strip(),
        check_in=data.check_in,
        check_out=data.check_out,
        guests_count=data.guests_count,
        total_price=total_price,
        status="pendiente",
        notes=(data.notes or "").strip(),
    )
    db.add(reservation)
    db.commit()
    db.refresh(reservation)
    reservation.room = room
    return _serialize_reservation(reservation)


@router.post("/me/{reservation_id}/cancel", response_model=ReservationResponse)
def cancel_my_reservation(
    reservation_id: int,
    db: Session = Depends(get_bd),
    current_user: User = Depends(get_current_user),
):
    reservation = (
        db.query(Reservation)
        .options(joinedload(Reservation.room))
        .filter(
            Reservation.id == reservation_id,
            Reservation.guest_email == current_user.email,
        )
        .first()
    )
    if not reservation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reserva no encontrada",
        )
    if reservation.status not in ("pendiente", "confirmada"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Esta reserva ya no puede cancelarse",
        )
    reservation.status = "cancelada"
    db.commit()
    db.refresh(reservation)
    return _serialize_reservation(reservation)


@router.get("/", response_model=List[ReservationResponse])
def list_reservations(
    status_filter: Optional[str] = None,
    db: Session = Depends(get_bd),
    admin: User = Depends(require_Admin),
):
    query = db.query(Reservation).options(joinedload(Reservation.room))
    if status_filter:
        query = query.filter(Reservation.status == status_filter)
    rows = query.order_by(Reservation.created_at.desc()).all()
    return [_serialize_reservation(r) for r in rows]


@router.post("/", response_model=ReservationResponse, status_code=status.HTTP_201_CREATED)
def create_reservation(
    data: ReservationCreate,
    db: Session = Depends(get_bd),
    admin: User = Depends(require_Admin),
):
    if data.check_out <= data.check_in:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La fecha de salida debe ser posterior a la fecha de entrada",
        )

    room = db.query(Room).filter(Room.id == data.room_id).first()
    if not room:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Habitación no encontrada",
        )

    nights = (data.check_out - data.check_in).days
    total_price = (
        data.total_price
        if data.total_price is not None and data.total_price > 0
        else Decimal(room.price_per_night) * nights
    )

    reservation = Reservation(
        room_id=data.room_id,
        guest_name=data.guest_name.strip(),
        guest_email=data.guest_email,
        guest_phone=(data.guest_phone or "").strip(),
        check_in=data.check_in,
        check_out=data.check_out,
        guests_count=data.guests_count,
        total_price=total_price,
        status=data.status or "pendiente",
        notes=(data.notes or "").strip(),
    )
    db.add(reservation)
    db.commit()
    db.refresh(reservation)
    reservation.room = room
    return _serialize_reservation(reservation)


@router.put("/{reservation_id}", response_model=ReservationResponse)
def update_reservation(
    reservation_id: int,
    data: ReservationUpdate,
    db: Session = Depends(get_bd),
    admin: User = Depends(require_Admin),
):
    reservation = (
        db.query(Reservation)
        .options(joinedload(Reservation.room))
        .filter(Reservation.id == reservation_id)
        .first()
    )
    if not reservation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reserva no encontrada",
        )

    update_data = data.model_dump(exclude_unset=True)
    new_check_in = update_data.get("check_in", reservation.check_in)
    new_check_out = update_data.get("check_out", reservation.check_out)
    if new_check_out <= new_check_in:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La fecha de salida debe ser posterior a la fecha de entrada",
        )

    new_room_id = update_data.get("room_id", reservation.room_id)
    room = db.query(Room).filter(Room.id == new_room_id).first()
    if not room:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Habitación no encontrada",
        )

    for key, value in update_data.items():
        if value is not None:
            setattr(reservation, key, value)

    if "total_price" not in update_data and (
        "room_id" in update_data or "check_in" in update_data or "check_out" in update_data
    ):
        nights = (reservation.check_out - reservation.check_in).days
        reservation.total_price = Decimal(room.price_per_night) * nights

    db.commit()
    db.refresh(reservation)
    reservation.room = room
    return _serialize_reservation(reservation)


@router.delete("/{reservation_id}", status_code=status.HTTP_200_OK)
def delete_reservation(
    reservation_id: int,
    db: Session = Depends(get_bd),
    admin: User = Depends(require_Admin),
):
    reservation = db.query(Reservation).filter(Reservation.id == reservation_id).first()
    if not reservation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reserva no encontrada",
        )
    db.delete(reservation)
    db.commit()
    return {"message": "Reserva eliminada correctamente"}
