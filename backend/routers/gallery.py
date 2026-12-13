from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List, Optional

from db.database import get_bd
from dependencies.auth_dependencies import require_Admin
from models.user_model import User
from models.gallery_model import GalleryImage
from schemas.gallery_schema import GalleryImageResponse
from services.media_service import  save_image, save_multiple, delete_image

router = APIRouter(
    prefix="/gallery",
    tags=["gallery"]
)

@router.get("/", response_model=List[GalleryImageResponse])
def get_gallery(db: Session = Depends(get_bd)):
    return db.query(GalleryImage).order_by(GalleryImage.created_at.desc()).all()

@router.post("/", response_model=GalleryImageResponse, status_code=status.HTTP_201_CREATED)
def upload_gallery_image(
    file:UploadFile = File(...), #multipart/form-data
    title: Optional[str] = Form(None),
    db: Session = Depends(get_bd),
    admin: User = Depends(require_Admin)
):
    file_url = save_image(file)
    try:
        new_image = GalleryImage(
            url = file_url,
            title=title.strip() if title else file.filename,
            uploaded_by = admin.email
        )
        db.add(new_image)
        db.commit()
        db.refresh(new_image)
        return new_image
    except Exception as e:
        db.rollback()
        delete_image(file_url) #limpiamos el archivo fisico si hay error al guardar en la bd
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"No se pudo registrar la imagen: {str(e)}"
        )

@router.post("/upload-file", status_code=status.HTTP_201_CREATED)
def upload_single_asset(
    file: UploadFile = File(...),
    admin: User = Depends(require_Admin),
):
    file_url = save_image(file)
    return{"url": file_url}

@router.post("/upload-multiple", status_code=status.HTTP_201_CREATED)
def upload_multiple_assets(
    files: List[UploadFile] = File(...),
    admin: User = Depends(require_Admin)
):
    urls = save_multiple(files)
    return {"urls": urls}

@router.delete("/{image_id}", status_code=status.HTTP_200_OK)
def delete_gallery_image(
    image_id:int,
    db: Session = Depends(get_bd),
    admin: User = Depends(require_Admin)
):
    db_image = db.query(GalleryImage).filter(GalleryImage.id == image_id).first()
    if not db_image:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Imagen no encontrada"
        )
    image_url = db_image.url
    db.delete(db_image)
    db.commit()

    delete_image(image_url)
    return {"message":"Imagen eliminada exitosamente"}