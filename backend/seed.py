import sys
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

# Permite ejecutar el script desde la raíz del proyecto o desde backend/
BACKEND_DIR = Path(__file__).resolve().parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from core.security import hash_password
from db.database import Base, SessionLocal, engine
from models.config_models import SiteConfig  # noqa: F401
from models.gallery_model import GalleryImage
from models.reservation_model import Reservation
from models.room_model import Room
from models.user_model import User

ADMIN_EMAIL = "admin@hotel.com"
ADMIN_PASSWORD = "Admin123*"
ALLOWED_IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}


def discover_static_images() -> list[str]:
    """Busca imágenes locales en backend/static/images excluyendo el logo."""
    images_dir = BACKEND_DIR / "static" / "images"
    if not images_dir.exists():
        return []

    found = []
    for file_path in sorted(images_dir.iterdir()):
        if (
            file_path.is_file()
            and file_path.suffix.lower() in ALLOWED_IMAGE_EXTENSIONS
            and file_path.name.lower() != "logo.png"
        ):
            found.append(f"/static/images/{file_path.name}")
    return found


def seed_admin_user(db) -> tuple[User, bool]:
    existing_admin = (
        db.query(User)
        .filter((User.email == ADMIN_EMAIL) | (User.role == "Admin"))
        .first()
    )
    if existing_admin:
        return existing_admin, False

    admin = User(
        names="Administrador",
        surname="Hotel",
        document_type="CC",
        document_number="1000000001",
        email=ADMIN_EMAIL,
        role="Admin",
        disabled=False,
        password=hash_password(ADMIN_PASSWORD),
    )
    db.add(admin)
    db.commit()
    db.refresh(admin)
    return admin, True


def seed_rooms(db, admin_email: str, local_images: list[str]) -> tuple[int, int]:
    fallback_urls = [
        "https://images.unsplash.com/photo-1611892440504-42a792e24d32?auto=format&fit=crop&w=1200&q=80",
        "https://images.unsplash.com/photo-1590490360182-c33d57733427?auto=format&fit=crop&w=1200&q=80",
        "https://images.unsplash.com/photo-1582719478250-c89cae4dc85b?auto=format&fit=crop&w=1200&q=80",
        "https://images.unsplash.com/photo-1566665797739-1674de7a421a?auto=format&fit=crop&w=1200&q=80",
    ]
    image_pool = local_images if local_images else fallback_urls

    def pick_images(index: int, count: int = 2) -> list[str]:
        selected = []
        for offset in range(min(count, len(image_pool))):
            selected.append(image_pool[(index + offset) % len(image_pool)])
        return selected

    rooms_data = [
        {
            "room_number": "101",
            "type": "Estandar",
            "description": "Habitación acogedora con cama queen, iluminación cálida y escritorio ideal para viajes de trabajo o descanso.",
            "price_per_night": Decimal("150000.00"),
            "capacity": 2,
            "amenities": ["Wi-Fi", "Aire acondicionado", "TV Smart", "Baño privado", "Escritorio"],
            "status": "disponible",
        },
        {
            "room_number": "102",
            "type": "Estandar",
            "description": "Espacio moderno con vista al jardín interior, cama doble confortable y excelente aislamiento acústico.",
            "price_per_night": Decimal("165000.00"),
            "capacity": 2,
            "amenities": ["Wi-Fi", "Aire acondicionado", "TV Smart", "Baño privado", "Caja fuerte"],
            "status": "disponible",
        },
        {
            "room_number": "103",
            "type": "Doble",
            "description": "Habitación amplia equipada con dos camas semidobles, perfecta para amigos o compañeros de viaje.",
            "price_per_night": Decimal("210000.00"),
            "capacity": 2,
            "amenities": ["Wi-Fi", "Aire acondicionado", "TV Smart", "Minibar", "Baño privado"],
            "status": "disponible",
        },
        {
            "room_number": "104",
            "type": "Doble",
            "description": "Habitación doble superior con balcón privado, ventanales amplios y zona de lectura.",
            "price_per_night": Decimal("230000.00"),
            "capacity": 3,
            "amenities": ["Wi-Fi", "Aire acondicionado", "Balcón", "Minibar", "Desayuno incluido"],
            "status": "disponible",
        },
        {
            "room_number": "201",
            "type": "Familiar",
            "description": "Diseñada para familias, con una cama king, dos camas sencillas y sala de estar integrada.",
            "price_per_night": Decimal("320000.00"),
            "capacity": 4,
            "amenities": ["Wi-Fi", "Aire acondicionado", "TV Smart", "Minibar", "Desayuno incluido", "Sala de estar"],
            "status": "disponible",
        },
        {
            "room_number": "202",
            "type": "Familiar",
            "description": "Habitación familiar espaciosa con dos ambientes conectados, bañera y vista a la piscina.",
            "price_per_night": Decimal("360000.00"),
            "capacity": 5,
            "amenities": ["Wi-Fi", "Aire acondicionado", "Vista a la piscina", "Bañera", "Desayuno incluido", "Caja fuerte"],
            "status": "disponible",
        },
        {
            "room_number": "203",
            "type": "Suite",
            "description": "Suite elegante con cama king, sala independiente, cafetera gourmet y balcón panorámico.",
            "price_per_night": Decimal("420000.00"),
            "capacity": 2,
            "amenities": ["Wi-Fi", "Aire acondicionado", "Balcón panorámico", "Cafetera", "Minibar", "Batas de baño"],
            "status": "disponible",
        },
        {
            "room_number": "204",
            "type": "Suite",
            "description": "Suite ejecutiva con tina de hidromasaje, espacio de trabajo privado y servicio a la habitación 24h.",
            "price_per_night": Decimal("460000.00"),
            "capacity": 3,
            "amenities": ["Wi-Fi", "Jacuzzi", "TV Smart", "Servicio 24h", "Minibar", "Desayuno incluido"],
            "status": "disponible",
        },
        {
            "room_number": "301",
            "type": "Suite Presidencial",
            "description": "Nuestra suite más exclusiva con terraza privada, jacuzzi exterior, comedor y vistas privilegiadas.",
            "price_per_night": Decimal("780000.00"),
            "capacity": 4,
            "amenities": ["Wi-Fi", "Jacuzzi privado", "Terraza", "Comedor", "Minibar premium", "Servicio 24h", "Desayuno incluido"],
            "status": "disponible",
        },
        {
            "room_number": "302",
            "type": "Suite Presidencial",
            "description": "Suite presidencial de lujo en el último piso con dos dormitorios, sala lounge y atención personalizada.",
            "price_per_night": Decimal("850000.00"),
            "capacity": 4,
            "amenities": ["Wi-Fi", "Vista panorámica", "Jacuzzi privado", "Sala lounge", "Bar privado", "Desayuno incluido"],
            "status": "disponible",
        },
        {
            "room_number": "C01",
            "type": "Cabaña",
            "description": "Cabaña independiente rodeada de naturaleza, terraza con hamaca y ambiente tranquilo para desconectarse.",
            "price_per_night": Decimal("390000.00"),
            "capacity": 4,
            "amenities": ["Wi-Fi", "Terraza con hamaca", "Cocina equipada", "Parqueadero privado", "Pet friendly"],
            "status": "disponible",
        },
        {
            "room_number": "C02",
            "type": "Cabaña",
            "description": "Cabaña premium para grupos o familias con zona BBQ privada, chimenea y acceso directo a senderos.",
            "price_per_night": Decimal("480000.00"),
            "capacity": 6,
            "amenities": ["Wi-Fi", "Zona BBQ", "Chimenea", "Cocina equipada", "Parqueadero privado", "Desayuno incluido"],
            "status": "disponible",
        },
    ]

    created = 0
    skipped = 0
    for idx, data in enumerate(rooms_data):
        exists = db.query(Room).filter(Room.room_number == data["room_number"]).first()
        if exists:
            skipped += 1
            continue

        room = Room(
            **data,
            images=pick_images(idx, count=2),
            created_by=admin_email,
            updated_by=admin_email,
        )
        db.add(room)
        created += 1

    db.commit()
    return created, skipped


def seed_gallery(db, admin_email: str, local_images: list[str]) -> tuple[int, int]:
    titles = [
        "Fachada principal del hotel",
        "Lobby y zona de recepción",
        "Suite con vista panorámica",
        "Piscina y zona de descanso",
        "Restaurante y bar del hotel",
        "Habitación doble superior",
        "Terraza y jardines exteriores",
        "Zona spa y relajación",
    ]

    if local_images:
        gallery_items = [
            {"url": url, "title": titles[idx % len(titles)]}
            for idx, url in enumerate(local_images)
        ]
    else:
        gallery_items = [
            {
                "url": "https://images.unsplash.com/photo-1542314831-068cd1dbfeeb?auto=format&fit=crop&w=1200&q=80",
                "title": "Fachada principal del hotel",
            },
            {
                "url": "https://images.unsplash.com/photo-1571896349842-33c89424de2d?auto=format&fit=crop&w=1200&q=80",
                "title": "Piscina y zona de descanso",
            },
            {
                "url": "https://images.unsplash.com/photo-1590490360182-c33d57733427?auto=format&fit=crop&w=1200&q=80",
                "title": "Suite principal",
            },
            {
                "url": "https://images.unsplash.com/photo-1551882547-ff40c63fe5fa?auto=format&fit=crop&w=1200&q=80",
                "title": "Lobby y recepción",
            },
            {
                "url": "https://images.unsplash.com/photo-1520250497591-112f2f40a3f4?auto=format&fit=crop&w=1200&q=80",
                "title": "Terraza exterior",
            },
        ]

    created = 0
    skipped = 0
    for item in gallery_items:
        exists = db.query(GalleryImage).filter(GalleryImage.url == item["url"]).first()
        if exists:
            skipped += 1
            continue

        img = GalleryImage(
            url=item["url"],
            title=item["title"],
            uploaded_by=admin_email,
        )
        db.add(img)
        created += 1

    db.commit()
    return created, skipped


def seed_reservations(db) -> tuple[int, int]:
    existing_count = db.query(Reservation).count()
    if existing_count > 0:
        return 0, existing_count

    rooms = db.query(Room).order_by(Room.room_number.asc()).all()
    if not rooms:
        return 0, 0

    today = date.today()
    samples = [
        {
            "room_idx": 0,
            "guest_name": "Carlos Mendoza",
            "guest_email": "carlos.mendoza@example.com",
            "guest_phone": "3104567890",
            "offset_start": 1,
            "nights": 3,
            "guests_count": 2,
            "status": "confirmada",
            "notes": "Llegada estimada a las 16:00.",
        },
        {
            "room_idx": 2,
            "guest_name": "Laura Gómez",
            "guest_email": "laura.gomez@example.com",
            "guest_phone": "3159876543",
            "offset_start": 3,
            "nights": 2,
            "guests_count": 2,
            "status": "pendiente",
            "notes": "Solicita almohadas adicionales.",
        },
        {
            "room_idx": 4,
            "guest_name": "Andrés Ramírez",
            "guest_email": "andres.ramirez@example.com",
            "guest_phone": "3201122334",
            "offset_start": -2,
            "nights": 4,
            "guests_count": 4,
            "status": "confirmada",
            "notes": "Viaje familiar con niños.",
        },
        {
            "room_idx": 6,
            "guest_name": "Sofía Herrera",
            "guest_email": "sofia.herrera@example.com",
            "guest_phone": "3005544332",
            "offset_start": -7,
            "nights": 2,
            "guests_count": 2,
            "status": "completada",
            "notes": "Estancia de aniversario.",
        },
        {
            "room_idx": 8,
            "guest_name": "Miguel Torres",
            "guest_email": "miguel.torres@example.com",
            "guest_phone": "3187766554",
            "offset_start": 5,
            "nights": 3,
            "guests_count": 3,
            "status": "cancelada",
            "notes": "Cancelación por cambio de itinerario.",
        },
    ]

    created = 0
    for s in samples:
        room = rooms[s["room_idx"] % len(rooms)]
        check_in = today + timedelta(days=s["offset_start"])
        check_out = check_in + timedelta(days=s["nights"])
        reservation = Reservation(
            room_id=room.id,
            guest_name=s["guest_name"],
            guest_email=s["guest_email"],
            guest_phone=s["guest_phone"],
            check_in=check_in,
            check_out=check_out,
            guests_count=s["guests_count"],
            total_price=Decimal(room.price_per_night) * s["nights"],
            status=s["status"],
            notes=s["notes"],
        )
        db.add(reservation)
        created += 1

    db.commit()
    return created, 0


def run_seed() -> None:
    Base.metadata.create_all(bind=engine)
    local_images = discover_static_images()

    db = SessionLocal()
    try:
        admin, admin_created = seed_admin_user(db)
        rooms_created, rooms_skipped = seed_rooms(db, admin.email, local_images)
        gallery_created, gallery_skipped = seed_gallery(db, admin.email, local_images)
        res_created, res_skipped = seed_reservations(db)

        print("=== SEED COMPLETADO ===")
        if admin_created:
            print(f"[Admin] Creado -> Email: {ADMIN_EMAIL} | Contraseña: {ADMIN_PASSWORD}")
        else:
            print(f"[Admin] Ya existía -> Email: {admin.email} (role={admin.role})")
        print(f"[Habitaciones] Insertadas: {rooms_created} | Omitidas (ya existían): {rooms_skipped}")
        print(f"[Galería] Insertadas: {gallery_created} | Omitidas (ya existían): {gallery_skipped}")
        print(f"[Reservas] Insertadas: {res_created} | Existentes: {res_skipped}")
        print(f"[Imágenes locales detectadas] {len(local_images)}")
    finally:
        db.close()


if __name__ == "__main__":
    run_seed()
