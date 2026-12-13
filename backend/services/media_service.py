import os
import uuid
import shutil
from pathlib import Path
from fastapi import UploadFile, HTTPException, status

UPLOAD_DIR = Path("static/images")
ALLOWED_TYPES= {
    "image/jpeg": "jpg",
    "image/png": "png",
    "image/webp": "webp"
}
MAX_FILE_SIZE = 5 * 1024 *1024 #5 MB por imagen

def _validate_and_save(file: UploadFile) -> str:
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tipo de archivo no permitido. Solo se aceptan imagenes en formato JPG, PNG y WEBP."
        )
    file.file.seek(0, os.SEEK_END) #movemos el cursor de lectura de bytes hasta el final
    file_size = file.file.tell() #obtenemos la posicion actual del cursor(nos va a dar el tamano en bytes)
    file.file.seek(0) #volvemos el cursor al inicio si no nos guarda un file con 0bytes

    if file_size > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La imagen supera el tamano maximo permitido de 5MB"
        )

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    ext = ALLOWED_TYPES[file.content_type]
    filename = f"{uuid.uuid4()}.{ext}"
    filepath = UPLOAD_DIR / filename

    with open(filepath, "wb") as buffer: #me abre un nuevo archivo en la ruta de destino en modo escritura binaria
        shutil.copyfileobj(file.file, buffer)

    return f"/static/images/{filename}"

def save_image(file: UploadFile) -> str:
    return _validate_and_save(file)

def save_multiple(files: list[UploadFile]) -> list[str]:
    urls = []
    try:
        for file in files:
            urls.append(_validate_and_save(file))
        return urls
    except Exception:
        for url in urls:
            delete_image(url)
        raise 

def delete_image(url: str) -> bool:
    if not url or not url.startswith("/static/images/"):
        return False

    filename = Path(url).name #me quedo solo con el nombre del archivo
    filepath = UPLOAD_DIR/filename

    if filepath.exists() and filepath.is_file():
        filepath.unlink()
        return True
    return False