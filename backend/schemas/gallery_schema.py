from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class GalleryImageResponse(BaseModel):
    id: int
    url: str
    title: Optional[str]
    uploaded_by: str
    created_at: datetime

    class Config:
        from_attributes = True

