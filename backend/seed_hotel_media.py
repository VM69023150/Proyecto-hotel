import sys
import urllib.error
import urllib.request
from decimal import Decimal
from pathlib import Path

# Permite ejecutar desde la raíz del proyecto o desde backend/
BACKEND_DIR = Path(__file__).resolve().parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from db.database import Base, SessionLocal, engine
from models.config_models import SiteConfig
from models.gallery_model import GalleryImage
from models.reservation_model import Reservation  # noqa: F401
from models.room_model import Room
from models.user_model import User

STATIC_IMAGES_DIR = BACKEND_DIR / "static" / "images"
MIN_IMAGE_BYTES = 15 * 1024  # 15 KB mínimo
REQUEST_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "image/jpeg,image/png,*/*;q=0.8",
}

# 8+ fotografías reales de habitaciones de hotel (con URLs de respaldo directas)
ROOM_IMAGE_SOURCES = [
    (
        "room_01_estandar.jpg",
        [
            "https://images.unsplash.com/photo-1611892440504-42a792e24d32?fm=jpg&fit=crop&w=1200&q=80",
            "https://images.pexels.com/photos/271624/pexels-photo-271624.jpeg?auto=compress&cs=tinysrgb&w=1200",
        ],
    ),
    (
        "room_02_estandar_plus.jpg",
        [
            "https://images.unsplash.com/photo-1631049307264-da0ec9d70304?fm=jpg&fit=crop&w=1200&q=80",
            "https://images.pexels.com/photos/164595/pexels-photo-164595.jpeg?auto=compress&cs=tinysrgb&w=1200",
        ],
    ),
    (
        "room_03_doble.jpg",
        [
            "https://images.unsplash.com/photo-1590490360182-c33d57733427?fm=jpg&fit=crop&w=1200&q=80",
            "https://images.pexels.com/photos/271618/pexels-photo-271618.jpeg?auto=compress&cs=tinysrgb&w=1200",
        ],
    ),
    (
        "room_04_doble_twin.jpg",
        [
            "https://images.unsplash.com/photo-1595576508898-0ad5c879a061?fm=jpg&fit=crop&w=1200&q=80",
            "https://images.pexels.com/photos/279746/pexels-photo-279746.jpeg?auto=compress&cs=tinysrgb&w=1200",
        ],
    ),
    (
        "room_05_suite.jpg",
        [
            "https://images.unsplash.com/photo-1582719478250-c89cae4dc85b?fm=jpg&fit=crop&w=1200&q=80",
            "https://images.pexels.com/photos/1457842/pexels-photo-1457842.jpeg?auto=compress&cs=tinysrgb&w=1200",
        ],
    ),
    (
        "room_06_suite_ejecutiva.jpg",
        [
            "https://images.unsplash.com/photo-1566665797739-1674de7a421a?fm=jpg&fit=crop&w=1200&q=80",
            "https://images.pexels.com/photos/262048/pexels-photo-262048.jpeg?auto=compress&cs=tinysrgb&w=1200",
        ],
    ),
    (
        "room_07_suite_panoramica.jpg",
        [
            "https://images.unsplash.com/photo-1578683010236-d716f9a3f461?fm=jpg&fit=crop&w=1200&q=80",
            "https://images.pexels.com/photos/271619/pexels-photo-271619.jpeg?auto=compress&cs=tinysrgb&w=1200",
        ],
    ),
    (
        "room_08_suite_presidencial.jpg",
        [
            "https://images.unsplash.com/photo-1618773928121-c32242e63f39?fm=jpg&fit=crop&w=1200&q=80",
            "https://images.pexels.com/photos/1743231/pexels-photo-1743231.jpeg?auto=compress&cs=tinysrgb&w=1200",
        ],
    ),
]

# 3 fotografías reales de áreas comunes para la galería
GALLERY_IMAGE_SOURCES = [
    (
        "gallery_lobby.jpg",
        "Lobby Principal y Zona de Descanso",
        [
            "https://images.unsplash.com/photo-1564501049412-61c2a3083791?fm=jpg&fit=crop&w=1400&q=80",
            "https://images.unsplash.com/photo-1551882547-ff40c63fe5fa?fm=jpg&fit=crop&w=1400&q=80",
            "https://images.pexels.com/photos/258154/pexels-photo-258154.jpeg?auto=compress&cs=tinysrgb&w=1400",
        ],
    ),
    (
        "gallery_piscina_interior.jpg",
        "Piscina Climatizada Interior",
        [
            "https://images.unsplash.com/photo-1540541338287-41700207dee6?fm=jpg&fit=crop&w=1400&q=80",
            "https://images.unsplash.com/photo-1519823551278-64ac92734fb1?fm=jpg&fit=crop&w=1400&q=80",
            "https://images.pexels.com/photos/261102/pexels-photo-261102.jpeg?auto=compress&cs=tinysrgb&w=1400",
        ],
    ),
    (
        "gallery_piscina_exterior.jpg",
        "Piscina al Aire Libre y Solárium",
        [
            "https://images.unsplash.com/photo-1571896349842-33c89424de2d?fm=jpg&fit=crop&w=1400&q=80",
            "https://images.unsplash.com/photo-1584132967334-10e028bd69f7?fm=jpg&fit=crop&w=1400&q=80",
            "https://images.pexels.com/photos/261169/pexels-photo-261169.jpeg?auto=compress&cs=tinysrgb&w=1400",
        ],
    ),
]


def is_valid_image_bytes(data: bytes) -> bool:
    """Verifica firma mágica de JPEG, PNG o WEBP."""
    if len(data) < 12:
        return False
    is_jpeg = data[:3] == b"\xff\xd8\xff"
    is_png = data[:8] == b"\x89PNG\r\n\x1a\n"
    is_webp = data[:4] == b"RIFF" and data[8:12] == b"WEBP"
    return is_jpeg or is_png or is_webp


def download_verified_image(filename: str, candidate_urls: list[str]) -> str:
    """Descarga una imagen directa, valida Content-Type, firma binaria y tamaño > 15 KB."""
    STATIC_IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    destination = STATIC_IMAGES_DIR / filename
    last_error = None

    for url in candidate_urls:
        try:
            req = urllib.request.Request(url, headers=REQUEST_HEADERS)
            with urllib.request.urlopen(req, timeout=25) as resp:
                status_code = getattr(resp, "status", 200)
                content_type = (resp.headers.get("Content-Type") or "").lower()
                data = resp.read()

            if status_code != 200:
                raise ValueError(f"HTTP {status_code}")
            if not content_type.startswith("image/"):
                raise ValueError(f"Content-Type inválido: {content_type}")
            if len(data) <= MIN_IMAGE_BYTES:
                raise ValueError(f"Archivo demasiado pequeño: {len(data)} bytes")
            if not is_valid_image_bytes(data):
                raise ValueError("Los bytes descargados no corresponden a JPEG/PNG/WEBP")

            destination.write_bytes(data)
            kb = len(data) / 1024
            print(f"  [OK] {filename} <- {content_type} ({kb:.1f} KB)")
            return f"/static/images/{filename}"
        except (urllib.error.URLError, urllib.error.HTTPError, ValueError, TimeoutError) as exc:
            last_error = f"{url} -> {exc}"
            print(f"  [Reintentando] {filename}: {last_error}")

    raise RuntimeError(f"No se pudo descargar ninguna imagen válida para {filename}: {last_error}")


def build_rooms_payload(room_urls: list[str]) -> list[dict]:
    def pair(primary_idx: int, secondary_idx: int) -> list[str]:
        return [room_urls[primary_idx % len(room_urls)], room_urls[secondary_idx % len(room_urls)]]

    return [
        {
            "room_number": "101",
            "type": "Estándar",
            "description": (
                "Habitación acogedora con cama Queen, lencería de algodón premium e iluminación cálida ideal para descansar. "
                "Cuenta con escritorio ergonómico, cortinas blackout y un baño moderno con ducha de agua caliente."
            ),
            "price_per_night": Decimal("165000.00"),
            "capacity": 2,
            "amenities": ["Wi-Fi gratis", "Aire acondicionado", "Smart TV", "Baño privado", "Escritorio", "Caja fuerte"],
            "status": "disponible",
            "images": pair(0, 1),
        },
        {
            "room_number": "102",
            "type": "Estándar",
            "description": (
                "Espacio contemporáneo orientado al jardín interior que garantiza silencio y confort durante toda tu estadía. "
                "Equipada con cama doble confortable, climatización silenciosa y amenidades esenciales de bienvenida."
            ),
            "price_per_night": Decimal("175000.00"),
            "capacity": 2,
            "amenities": ["Wi-Fi gratis", "Aire acondicionado", "Smart TV", "Baño privado", "Secador de cabello", "Desayuno incluido"],
            "status": "disponible",
            "images": pair(1, 0),
        },
        {
            "room_number": "103",
            "type": "Doble",
            "description": (
                "Habitación luminosa de ambiente elegante con cama King y zona de descanso junto al ventanal. "
                "Perfecta para parejas o viajeros corporativos que buscan amplitud, conectividad de alta velocidad y comodidad."
            ),
            "price_per_night": Decimal("220000.00"),
            "capacity": 2,
            "amenities": ["Wi-Fi gratis", "Aire acondicionado", "Smart TV", "Minibar", "Caja fuerte", "Desayuno incluido"],
            "status": "disponible",
            "images": pair(2, 0),
        },
        {
            "room_number": "104",
            "type": "Doble",
            "description": (
                "Habitación doble superior con balcón privado y acabados en madera natural que brindan calidez. "
                "Incluye minibar surtido, área de café de cortesía y acceso directo a todas las zonas comunes del hotel."
            ),
            "price_per_night": Decimal("245000.00"),
            "capacity": 2,
            "amenities": ["Wi-Fi gratis", "Aire acondicionado", "Smart TV", "Minibar", "Balcón privado", "Cafetera"],
            "status": "disponible",
            "images": pair(2, 4),
        },
        {
            "room_number": "201",
            "type": "Doble Twin",
            "description": (
                "Diseñada con dos camas semidobles independientes y colchones ortopédicos de alto confort para descansar sin interrupciones. "
                "Ideal para amigos, colegas o familias pequeñas que valoran amplitud y funcionalidad en cada detalle."
            ),
            "price_per_night": Decimal("235000.00"),
            "capacity": 2,
            "amenities": ["Wi-Fi gratis", "Aire acondicionado", "Smart TV", "Dos camas independientes", "Escritorio", "Desayuno incluido"],
            "status": "disponible",
            "images": pair(3, 1),
        },
        {
            "room_number": "202",
            "type": "Doble Twin",
            "description": (
                "Amplia habitación Doble Twin en segundo nivel con excelente iluminación natural y ventanales con aislamiento acústico. "
                "Dispone de clóset espacioso, minibar, baño con ducha tipo lluvia y servicio a la habitación."
            ),
            "price_per_night": Decimal("265000.00"),
            "capacity": 3,
            "amenities": ["Wi-Fi gratis", "Aire acondicionado", "Smart TV", "Minibar", "Ducha tipo lluvia", "Servicio a la habitación"],
            "status": "disponible",
            "images": pair(3, 5),
        },
        {
            "room_number": "203",
            "type": "Suite",
            "description": (
                "Elegante suite con dormitorio principal, cama King y sala de estar independiente para relajarse con total privacidad. "
                "Ofrece balcón privado, estación de café gourmet y un baño amplio equipado con batas y amenidades premium."
            ),
            "price_per_night": Decimal("390000.00"),
            "capacity": 3,
            "amenities": ["Wi-Fi gratis", "Aire acondicionado", "Smart TV", "Minibar", "Balcón privado", "Sala de estar", "Batas de baño"],
            "status": "disponible",
            "images": pair(4, 6),
        },
        {
            "room_number": "204",
            "type": "Suite",
            "description": (
                "Suite familiar de diseño moderno con generosos espacios, sofá cama de lujo y vista privilegiada hacia la zona de piscina. "
                "Pensada para estadías prolongadas con el equilibrio perfecto entre confort residencial y atención hotelera."
            ),
            "price_per_night": Decimal("430000.00"),
            "capacity": 4,
            "amenities": ["Wi-Fi gratis", "Aire acondicionado", "Smart TV", "Minibar", "Sofá cama", "Vista a la piscina", "Desayuno incluido"],
            "status": "disponible",
            "images": pair(6, 4),
        },
        {
            "room_number": "301",
            "type": "Suite Ejecutiva",
            "description": (
                "Suite Ejecutiva concebida para viajes de negocios de alto nivel, con estación de trabajo privada y conexión Wi-Fi de fibra óptica. "
                "Combina un dormitorio de lujo con zona de reuniones informal, cafetera expreso y servicio de lavandería preferencial."
            ),
            "price_per_night": Decimal("480000.00"),
            "capacity": 2,
            "amenities": ["Wi-Fi gratis", "Aire acondicionado", "Smart TV 55\"", "Minibar", "Escritorio ejecutivo", "Cafetera expreso", "Servicio 24h"],
            "status": "disponible",
            "images": pair(5, 6),
        },
        {
            "room_number": "302",
            "type": "Suite Ejecutiva",
            "description": (
                "Ubicada en planta superior con ventanales panorámicos y balcón privado ideal para disfrutar el atardecer de Puerto Asís. "
                "Incluye tina de hidromasaje, cama King, menú de almohadas y desayuno buffet de cortesía cada mañana."
            ),
            "price_per_night": Decimal("520000.00"),
            "capacity": 3,
            "amenities": ["Wi-Fi gratis", "Aire acondicionado", "Smart TV 55\"", "Minibar", "Balcón privado", "Hidromasaje", "Desayuno incluido"],
            "status": "disponible",
            "images": pair(6, 5),
        },
        {
            "room_number": "303",
            "type": "Suite Presidencial",
            "description": (
                "Exclusiva Suite Presidencial con sala lounge, comedor privado y terraza amplia con vista abierta a la ciudad y la naturaleza. "
                "Equipada con jacuzzi privado, bar de cortesía y atención personalizada las 24 horas para una experiencia inolvidable."
            ),
            "price_per_night": Decimal("760000.00"),
            "capacity": 4,
            "amenities": ["Wi-Fi gratis", "Aire acondicionado", "Smart TV 65\"", "Minibar premium", "Terraza privada", "Jacuzzi", "Servicio 24h"],
            "status": "disponible",
            "images": pair(7, 4),
        },
        {
            "room_number": "304",
            "type": "Suite Presidencial",
            "description": (
                "La estancia más distinguida del hotel, con dos ambientes amplios, acabados de lujo y vestier independiente. "
                "Disfruta de balcón panorámico, hidromasaje doble, desayuno en la habitación y todos los privilegios VIP del hotel."
            ),
            "price_per_night": Decimal("840000.00"),
            "capacity": 4,
            "amenities": ["Wi-Fi gratis", "Aire acondicionado", "Smart TV 65\"", "Minibar premium", "Balcón panorámico", "Jacuzzi doble", "Desayuno incluido"],
            "status": "disponible",
            "images": pair(7, 6),
        },
    ]


def cleanup_unused_test_images(keep_urls: set[str], db) -> int:
    """Elimina archivos locales antiguos que ya no están referenciados (sin tocar logo.png ni el logo activo)."""
    keep_names = {"logo.png"}
    for url in keep_urls:
        if url.startswith("/static/images/"):
            keep_names.add(Path(url).name)

    cfg = db.query(SiteConfig).first()
    if cfg and cfg.logo_url and cfg.logo_url.startswith("/static/images/"):
        keep_names.add(Path(cfg.logo_url).name)

    removed = 0
    if STATIC_IMAGES_DIR.exists():
        for file_path in STATIC_IMAGES_DIR.iterdir():
            if file_path.is_file() and file_path.name not in keep_names:
                file_path.unlink()
                removed += 1
    return removed


def run() -> None:
    Base.metadata.create_all(bind=engine)

    print("=== 1. DESCARGANDO IMÁGENES DE HABITACIONES ===")
    room_urls = [
        download_verified_image(filename, urls)
        for filename, urls in ROOM_IMAGE_SOURCES
    ]

    print("\n=== 2. DESCARGANDO IMÁGENES DE GALERÍA ===")
    gallery_items = []
    for filename, title, urls in GALLERY_IMAGE_SOURCES:
        url = download_verified_image(filename, urls)
        gallery_items.append({"url": url, "title": title})

    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.role == "Admin").first()
        admin_email = admin.email if admin else "admin@hotel.com"

        print("\n=== 3. ACTUALIZANDO GALERÍA EN POSTGRESQL ===")
        deleted_gallery = db.query(GalleryImage).delete()
        for item in gallery_items:
            db.add(
                GalleryImage(
                    url=item["url"],
                    title=item["title"],
                    uploaded_by=admin_email,
                )
            )
        db.commit()
        print(f"  Registros previos eliminados: {deleted_gallery} | Nuevos registrados: {len(gallery_items)}")

        print("\n=== 4. ACTUALIZANDO LAS 12 HABITACIONES EN POSTGRESQL ===")
        rooms_payload = build_rooms_payload(room_urls)
        existing_rooms = db.query(Room).order_by(Room.id.asc()).all()

        # Paso intermedio para evitar conflictos de unique(room_number) al reasignar números en sitio
        for idx, room in enumerate(existing_rooms[: len(rooms_payload)]):
            room.room_number = f"TMP-{room.id}-{idx}"
        db.flush()

        updated_count = 0
        created_count = 0
        for idx, data in enumerate(rooms_payload):
            if idx < len(existing_rooms):
                room = existing_rooms[idx]
                room.room_number = data["room_number"]
                room.type = data["type"]
                room.description = data["description"]
                room.price_per_night = data["price_per_night"]
                room.capacity = data["capacity"]
                room.amenities = data["amenities"]
                room.status = data["status"]
                room.images = data["images"]
                room.updated_by = admin_email
                updated_count += 1
            else:
                db.add(
                    Room(
                        **data,
                        created_by=admin_email,
                        updated_by=admin_email,
                    )
                )
                created_count += 1

        # Si hubiera habitaciones sobrantes por encima de 12, las eliminamos
        extra_removed = 0
        for extra in existing_rooms[len(rooms_payload) :]:
            db.delete(extra)
            extra_removed += 1

        db.commit()
        print(
            f"  Habitaciones actualizadas: {updated_count} | Creadas: {created_count} | "
            f"Sobrantes eliminadas: {extra_removed}"
        )

        # Limpiar archivos antiguos de prueba en static/images (sin tocar logo ni las recién descargadas)
        keep_urls = set(room_urls) | {item["url"] for item in gallery_items}
        removed_files = cleanup_unused_test_images(keep_urls, db)
        print(f"\n=== 5. LIMPIEZA DE ARCHIVOS DE PRUEBA ANTIGUOS ===\n  Archivos eliminados: {removed_files}")

        # Verificación final de integridad en disco
        print("\n=== 6. VERIFICACIÓN DE RUTAS EN DISCO ===")
        all_db_rooms = db.query(Room).order_by(Room.room_number.asc()).all()
        all_db_gallery = db.query(GalleryImage).order_by(GalleryImage.id.asc()).all()

        missing = []
        for r in all_db_rooms:
            for img_url in r.images or []:
                disk_path = BACKEND_DIR / img_url.lstrip("/")
                if not disk_path.is_file() or disk_path.stat().st_size <= MIN_IMAGE_BYTES:
                    missing.append((f"Room {r.room_number}", img_url))
        for g in all_db_gallery:
            disk_path = BACKEND_DIR / g.url.lstrip("/")
            if not disk_path.is_file() or disk_path.stat().st_size <= MIN_IMAGE_BYTES:
                missing.append((f"Gallery {g.id}", g.url))

        if missing:
            raise RuntimeError(f"Se encontraron rutas rotas o inválidas: {missing}")

        print(f"  [OK] {len(all_db_rooms)} habitaciones y {len(all_db_gallery)} imágenes de galería verificadas sin enlaces rotos.")
    finally:
        db.close()


if __name__ == "__main__":
    run()
