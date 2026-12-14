from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from db.database import get_bd
from dependencies.auth_dependencies import require_Admin
from models.user_model import User
from schemas.room_schema import RoomCreate, RoomUpdate, RoomResponse
from services import room_service

router = APIRouter(
    prefix="/rooms",
    tags=["rooms"],
)

@router.get("/", response_model=List[RoomResponse])
def list_rooms(
    skip: int = 0,
    limit: Optional[int] = None,
    status_filter: Optional[str] = None,
    type_filter: Optional[str] = None,
    db: Session = Depends(get_bd)
):
    return room_service.get_rooms(
        db,
        skip=skip,
        limit=limit,
        status=status_filter,
        room_type=type_filter
    )

@router.get("/{room_id}", response_model=RoomResponse)
def get_room(room_id: int, db: Session = Depends(get_bd)):
    db_room = room_service.get_room_by_id(db, room_id)
    if not db_room:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Habitacion no encontrada"
        )
    return db_room

@router.post("/", response_model=RoomResponse, status_code=status.HTTP_201_CREATED)
def create_room(
    room_in: RoomCreate,
    db: Session = Depends(get_bd),
    admin: User = Depends(require_Admin)
):
    if room_service.get_room_by_number(db, room_in.room_number):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"La habitacion {room_in.room_number} ya existe"
        )
    return room_service.create_room(db, room_in.model_dump(),admin.email)

@router.put("/{room_id}", response_model=RoomResponse)
def update_room(
    room_id: int,
    room_in: RoomUpdate,
    db: Session = Depends(get_bd),
    admin:User = Depends(require_Admin),
):
    existing= room_service.get_room_by_id(db, room_id)
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Habitacion no encontrada"
        )

    if room_in.room_number and room_in.room_number != existing.room_number:
        if room_service.get_room_by_number(db, room_in.room_number):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"El numero de habitacion {room_in.room_number} ya esta en uso"
            )
    updated = room_service.update_room(
        db,
        room_id,
        room_in.model_dump(exclude_unset=True),
        admin.email
    )
    return updated

@router.delete("/{room_id}", status_code=status.HTTP_200_OK)
def delete_room(
    room_id: int,
    db: Session = Depends(get_bd),
    admin: User = Depends(require_Admin)
):
    if not room_service.delete_room(db, room_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Habitacion no encontrada"
        )
    return {"message": "Habitacion eliminada correctamente"}