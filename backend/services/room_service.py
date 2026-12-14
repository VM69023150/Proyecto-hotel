from sqlalchemy.orm import Session
from typing import Optional
from models.room_model import Room
from services.media_service import delete_image

def get_rooms(
        db: Session,
        skip: int = 0,
        limit: Optional[int] = None,
        status: Optional[str] = None,
        room_type: Optional[str] = None,
):
    query = db.query(Room)

    if status:
        query = query.filter(Room.status == status)
    if room_type:
        query = query.filter(Room.type.ilike(f"%{room_type}%"))

    query = query.order_by(Room.room_number.asc())
    if skip:
        query = query.offset(skip)
    if limit is not None:
        query = query.limit(limit)
    return query.all()

def get_room_by_id(db: Session, room_id: int):
    return db.query(Room).filter(Room.id == room_id).first()

def get_room_by_number(db: Session, room_number: str):
    return db.query(Room).filter(Room.room_number == room_number).first()

def create_room(db: Session, room_data: dict, admin_email:str):
    new_room = Room(
        **room_data,
        created_by = admin_email,
        updated_by = admin_email,
    )
    db.add(new_room)
    db.commit()
    db.refresh(new_room)
    return new_room

def update_room(db: Session, room_id: int, room_data: dict, admin_email:str):
    db_room = get_room_by_id(db, room_id)
    if not db_room:
        return None

    for key, value in room_data.items():
        if hasattr(db_room, key) and value is not None:
            setattr(db_room, key, value)

    db_room.updated_by = admin_email
    db.commit()
    db.refresh(db_room)
    return db_room

def delete_room(db: Session, room_id: int) -> bool:
    db_room = get_room_by_id(db, room_id)
    if not db_room:
        return False
    images_to_delete = list(db_room.images or [])
    db.delete(db_room)
    db.commit()

    for img_url in images_to_delete:
        delete_image(img_url)
    return True

