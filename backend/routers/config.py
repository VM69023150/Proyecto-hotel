from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from db.database import get_bd
from models.config_models import SiteConfig
from schemas.config_schema import SiteConfigUpdate, SiteConfigResponse
from dependencies.auth_dependencies import require_Admin
from models.user_model import User
from services.media_service import save_image, delete_image

router = APIRouter(
    prefix="/config",
    tags=["Configuracion"]
)

def _get_or_create_config(db:Session) -> SiteConfig:
    config = db.query(SiteConfig).first()
    if not config:
        config = SiteConfig(
            hotel_name = "ADSO Hotel",
            menu = [
                {"title":"Inicio", "path":"/" },
                {"title":"Habitaciones", "path":"/rooms" },
                {"title":"Galeria", "path":"/gallery" },
            ],
            social_networks=[]
        )
        db.add(config)
        db.commit()
        db.refresh(config)
    return config

@router.get("", response_model=SiteConfigResponse)
def get_config(db:Session = Depends(get_bd)):
    return _get_or_create_config(db)

@router.put("", response_model=SiteConfigResponse)
def update_config(
    data: SiteConfigUpdate,
    db: Session = Depends(get_bd),
    admin: User = Depends(require_Admin)
):
    config = _get_or_create_config(db)
    for key, value in data.model_dump().items():
        setattr(config, key, value)
    db.commit()
    db.refresh(config)
    return config

@router.post("/logo", response_model=SiteConfigResponse)
def upload_config_logo(
    file: UploadFile = File(...),
    db: Session = Depends(get_bd),
    admin: User = Depends(require_Admin)
):
    config = _get_or_create_config(db)
    old_logo = config.logo_url
    new_logo_url = save_image(file)

    config.logo_url = new_logo_url
    db.commit()
    db.refresh(config)

    if old_logo and old_logo != "/static/images/logo.png" and old_logo != new_logo_url:
        delete_image(old_logo)
    return config

