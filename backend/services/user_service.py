from sqlalchemy.orm import Session
from models.user_model import User
from core.security import hash_password

def get_user_by_email(db: Session, email: str):
    return db.query(User). filter(User.email == email).first()

def get_user_by_document(db: Session, document_number: str):
    if not document_number:
        return None
    return db.query(User).filter(User.document_number == document_number).first()

def get_user_by_id(db: Session, user_id: int):
    return db.query(User).filter(User.id == user_id).first()

def get_users(db: Session, page: int = 1, limit: int = 10):
    skip = (page - 1) * limit
    return db.query(User).offset(skip).limit(limit).all()

def delete_user( db: Session, user_id: int) -> bool:
    db_user = get_user_by_id(db, user_id)
    if not db_user:
        return False
    db.delete(db_user)
    db.commit()
    return True

def create_user(db:Session, data:dict):
    user_data = dict(data)
    user_data.pop("id",None) #Aseguro que postgres le asigne el id autoincremental
    user_data["password"] = hash_password(user_data["password"])
    new_user = User(**user_data)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

def update_user(db:Session, data:dict):
    user_id = data.get("id")
    db_user = get_user_by_id(db, user_id)
    if not db_user:
        return None

    update_data = dict(data)
    update_data.pop("id", None)

    if "password" in update_data and update_data["password"]:
        update_data["password"] = hash_password(update_data["password"])
    else:
        update_data.pop("password", None) #No sobreescribe la contrasena si viene vacia

    for key, value in update_data.items():
        if hasattr(db_user, key) and value is not None:# hasattr (has attribute)Verifica que el campo de data_update exista en el modelo
            setattr(db_user, key, value)
    db.commit()
    db.refresh(db_user)
    return db_user
