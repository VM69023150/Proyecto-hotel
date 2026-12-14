from fastapi import FastAPI
from db.database import engine, Base
from routers import config, users, auth, rooms, gallery, reservations
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

Base.metadata.create_all(bind= engine)

app = FastAPI()

origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:5174",
    "http://127.0.0.1:5174",
    "http://localhost:4173",
    "http://127.0.0.1:4173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_origin_regex=r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(config.router)
app.include_router(users.router)
app.include_router(auth.router)
app.include_router(rooms.router)
app.include_router(gallery.router)
app.include_router(reservations.router)
app.mount("/static", StaticFiles(directory="static"), name="static")