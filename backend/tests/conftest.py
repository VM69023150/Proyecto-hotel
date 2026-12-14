import os
import sys
from decimal import Decimal
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.dialects.postgresql import JSON as PG_JSON
from sqlalchemy.dialects.postgresql import JSONB as PG_JSONB
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

# Asegura que StaticFiles(directory="static") encuentre backend/static sin importar desde dónde se ejecute pytest
os.chdir(BACKEND_DIR)


# Compatibilidad de tipos JSON / JSONB de PostgreSQL con SQLite en memoria
@compiles(PG_JSONB, "sqlite")
def _compile_jsonb_sqlite(element, compiler, **kw):
    return "JSON"


@compiles(PG_JSON, "sqlite")
def _compile_pg_json_sqlite(element, compiler, **kw):
    return "JSON"


# Motor SQLite temporal en memoria (nunca toca la base PostgreSQL real)
SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///:memory:"
test_engine = create_engine(
    SQLALCHEMY_TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

# Reemplazamos engine y SessionLocal antes de importar main para evitar conexiones a PostgreSQL al importar
import db.database as database_module

database_module.engine = test_engine
database_module.SessionLocal = TestingSessionLocal

from core.security import create_access_token, hash_password
from db.database import Base, get_bd
from main import app
from models.config_models import SiteConfig  # noqa: F401
from models.gallery_model import GalleryImage  # noqa: F401
from models.reservation_model import Reservation  # noqa: F401
from models.room_model import Room
from models.user_model import User


@pytest.fixture()
def db_session():
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture()
def client(db_session):
    def override_get_bd():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_bd] = override_get_bd
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture()
def admin_user(db_session):
    user = User(
        names="Admin",
        surname="Test",
        document_type="CC",
        document_number="1000000100",
        email="admin.test@hotel.com",
        role="Admin",
        disabled=False,
        password=hash_password("AdminPass123*"),
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture()
def guest_user(db_session):
    user = User(
        names="Cliente",
        surname="Prueba",
        document_type="CC",
        document_number="2000000200",
        email="cliente.test@hotel.com",
        role="guest",
        disabled=False,
        password=hash_password("GuestPass123*"),
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture()
def admin_headers(admin_user):
    token = create_access_token({"sub": admin_user.email})
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def guest_headers(guest_user):
    token = create_access_token({"sub": guest_user.email})
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def sample_rooms(db_session, admin_user):
    types = ["Estándar", "Doble", "Doble Twin", "Suite", "Suite Ejecutiva", "Suite Presidencial"]
    created = []
    for i in range(12):
        room_num = f"{101 + i}"
        status_val = "disponible" if i < 10 else ("ocupada" if i == 10 else "mantenimiento")
        room = Room(
            room_number=room_num,
            type=types[i % len(types)],
            description=f"Descripción detallada de prueba para habitación {room_num}.",
            price_per_night=Decimal(150000 + i * 25000),
            capacity=2 + (i % 3),
            amenities=["Wi-Fi gratis", "Aire acondicionado", "Smart TV"],
            status=status_val,
            images=["/static/images/room_01_estandar.jpg"],
            created_by=admin_user.email,
            updated_by=admin_user.email,
        )
        db_session.add(room)
        created.append(room)
    db_session.commit()
    for r in created:
        db_session.refresh(r)
    return created
