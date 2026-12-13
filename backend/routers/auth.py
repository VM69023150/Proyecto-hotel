from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import datetime, timedelta, timezone
from jose import jwt, JWTError
from core.config import SECRET, ALGORITHM
from core.security import create_access_token, create_refresh_token, verify_password, hash_password
from db.database import get_bd
from services.user_service import get_user_by_email, get_user_by_document, create_user
from schemas.user_schema import UserCreate, UserResponse, Token, ForgotPasswordRequest, ResetPasswordRequest

router = APIRouter(
    prefix="/auth",
    tags=["auth"]
)

def create_reset_token(email: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    to_encode = {
        "sub": email,
        "type": "password_reset",
        "exp": expire
    }
    return jwt.encode(to_encode, SECRET, algorithm=ALGORITHM)

@router.post("/login", response_model=Token)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_bd)
):
    user_db = get_user_by_email(db, form_data.username)

    if not user_db:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email no registrado"
        )

    if not verify_password(form_data.password, user_db.password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Contrasena invalida"
        )

    access_token = create_access_token({"sub": user_db.email})
    refresh_token = create_refresh_token({"sub": user_db.email})

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register_guest(user_data: UserCreate, db: Session = Depends(get_bd)):
    user_dic = user_data.model_dump()
    user_dic["role"] = "guest"
    user_dic["disabled"] = False

    if get_user_by_email(db, user_dic["email"]):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El email ya esta registrado"
        )

    if user_dic.get("document_number") and get_user_by_document(db, user_dic["document_number"]):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El numero de documento ya esta registrado"
        )
    
    return create_user(db, user_dic)

@router.post("/forgot-password", status_code=status.HTTP_200_OK)
def forgot_password(data: ForgotPasswordRequest, db: Session = Depends(get_bd)):
    user_db = get_user_by_email(db, data.email)
    if user_db:
        reset_token = create_reset_token(user_db.email)
        reset_link = f"http://localhost:5173/reset-password?token={reset_token}"
        #SMTP
        print(f"\n[RECUPERACION DE CONTRASEÑA] Enlace para {user_db.email}: \n {reset_link}\n")
    return{
        "message":"Si el correo esta registrado, recibiras instrucciones para reestablecer contraseñas"
    }

@router.post("/reset-password", status_code=status.HTTP_200_OK)
def reset_password(data: ResetPasswordRequest, db: Session= Depends(get_bd)):
    credential_exception = HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="El enlace de recuperacion es invalido o a expirado."
    )

    try:
        payload = jwt.decode(data.token, SECRET, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        token_type: str = payload.get("type")

        if email is None or token_type != "password_reset":
            raise credential_exception
    except JWTError:
        raise credential_exception

    user_db = get_user_by_email(db, email)
    if not user_db:
        raise credential_exception

    #actualizar la contraseña hasheada en postgresql
    user_db.password = hash_password(data.new_password)
    db.commit()

    return {"message":"Contraseña actualizada correctamente."}