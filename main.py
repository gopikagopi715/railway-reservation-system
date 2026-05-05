from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from backend.db import DB_PATH, get_conn, init_db

PROJECT_ROOT = Path(__file__).resolve().parent
SDK_DIR = PROJECT_ROOT / "backend" / "sdk"

MAX_BOOKINGS = 999

app = FastAPI(title="Railway Reservation API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class BookingCreate(BaseModel):
    type: str = "booking"
    passenger_name: str = Field(..., min_length=1)
    email: str = Field(..., min_length=3)
    train_id: str
    train_name: str
    from_station: str
    to_station: str
    departure: str
    arrival: str
    travel_date: str
    seat_class: str
    fare: float = Field(..., ge=0)
    status: str = "confirmed"
    booked_at: str
    pnr: str = Field(..., min_length=1)


class BookingUpdate(BaseModel):
    status: str | None = None


class RegisterRequest(BaseModel):
    name: str = Field(..., min_length=1)
    email: str = Field(..., min_length=3)
    password: str = Field(..., min_length=6)


class LoginRequest(BaseModel):
    email: str = Field(..., min_length=3)
    password: str = Field(..., min_length=6)


def _row_to_booking(row: dict) -> dict:
    return {
        "type": row["type"],
        "passenger_name": row["passenger_name"],
        "email": row["email"],
        "train_id": row["train_id"],
        "train_name": row["train_name"],
        "from_station": row["from_station"],
        "to_station": row["to_station"],
        "departure": row["departure"],
        "arrival": row["arrival"],
        "travel_date": row["travel_date"],
        "seat_class": row["seat_class"],
        "fare": row["fare"],
        "status": row["status"],
        "booked_at": row["booked_at"],
        "pnr": row["pnr"],
        "__backendId": str(row["id"]),
    }


@app.on_event("startup")
def startup() -> None:
    init_db()


@app.get("/api/health")
def health() -> dict:
    return {"ok": True, "database": str(DB_PATH)}


@app.post("/api/auth/register")
def register_user(body: RegisterRequest) -> dict:
    email = body.email.strip().lower()
    if "@" not in email:
        raise HTTPException(status_code=400, detail="Invalid email.")
    with get_conn() as conn:
        existing = conn.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
        if existing:
            raise HTTPException(status_code=400, detail="Email already registered.")
        conn.execute(
            """
            INSERT INTO users (name, email, password, created_at)
            VALUES (?, ?, ?, NOW())
            """,
            (body.name.strip(), email, body.password),
        )
        conn.commit()
    return {"ok": True, "user": {"name": body.name.strip(), "email": email}}


@app.post("/api/auth/login")
def login_user(body: LoginRequest) -> dict:
    email = body.email.strip().lower()
    with get_conn() as conn:
        row = conn.execute(
            "SELECT name, email, password FROM users WHERE email = ?",
            (email,),
        ).fetchone()
    if not row or row["password"] != body.password:
        raise HTTPException(status_code=401, detail="Invalid email or password.")
    return {"ok": True, "user": {"name": row["name"], "email": row["email"]}}


@app.get("/api/stations")
def list_stations() -> list[str]:
    with get_conn() as conn:
        rows = conn.execute("SELECT name FROM stations ORDER BY name").fetchall()
    return [r["name"] for r in rows]


@app.get("/api/trains")
def list_trains(from_station: str | None = None, to_station: str | None = None) -> list[dict]:
    q = "SELECT id, name, from_station, to_station, dep, arr, duration FROM trains WHERE 1=1"
    params: list = []
    if from_station:
        q += " AND from_station = ?"
        params.append(from_station)
    if to_station:
        q += " AND to_station = ?"
        params.append(to_station)
    q += " ORDER BY id"
    with get_conn() as conn:
        rows = conn.execute(q, params).fetchall()
    return [
        {
            "id": r["id"],
            "name": r["name"],
            "from": r["from_station"],
            "to": r["to_station"],
            "dep": r["dep"],
            "arr": r["arr"],
            "duration": r["duration"],
        }
        for r in rows
    ]


@app.get("/api/bookings")
def list_bookings() -> list[dict]:
    with get_conn() as conn:
        rows = conn.execute(
            """
            SELECT id, type, passenger_name, email, train_id, train_name,
                   from_station, to_station, departure, arrival, travel_date,
                   seat_class, fare, status, booked_at, pnr
            FROM bookings ORDER BY booked_at DESC
            """
        ).fetchall()
    return [_row_to_booking(dict(r)) for r in rows]


@app.post("/api/bookings")
def create_booking(body: BookingCreate) -> dict:
    with get_conn() as conn:
        n = conn.execute("SELECT COUNT(*) AS c FROM bookings").fetchone()["c"]
        if n >= MAX_BOOKINGS:
            raise HTTPException(status_code=400, detail="Booking limit reached (999).")
        train = conn.execute("SELECT id FROM trains WHERE id = ?", (body.train_id,)).fetchone()
        if not train:
            raise HTTPException(status_code=400, detail="Unknown train_id.")
        try:
            cur = conn.execute(
                """
                INSERT INTO bookings (
                    type, passenger_name, email, train_id, train_name,
                    from_station, to_station, departure, arrival, travel_date,
                    seat_class, fare, status, booked_at, pnr
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    body.type,
                    body.passenger_name,
                    str(body.email),
                    body.train_id,
                    body.train_name,
                    body.from_station,
                    body.to_station,
                    body.departure,
                    body.arrival,
                    body.travel_date,
                    body.seat_class,
                    body.fare,
                    body.status,
                    body.booked_at,
                    body.pnr,
                ),
            )
            conn.commit()
            new_id = cur.lastrowid
        except Exception as e:
            conn.rollback()
            if "UNIQUE" in str(e).upper() or "DUPLICATE" in str(e).upper():
                raise HTTPException(status_code=400, detail="PNR already exists.") from e
            raise HTTPException(status_code=500, detail="Could not create booking.") from e
    with get_conn() as conn:
        row = conn.execute(
            """
            SELECT id, type, passenger_name, email, train_id, train_name,
                   from_station, to_station, departure, arrival, travel_date,
                   seat_class, fare, status, booked_at, pnr
            FROM bookings WHERE id = ?
            """,
            (new_id,),
        ).fetchone()
    return _row_to_booking(dict(row))


@app.patch("/api/bookings/{booking_id}")
def update_booking(booking_id: int, body: BookingUpdate) -> dict:
    if body.status is None:
        raise HTTPException(status_code=400, detail="No fields to update.")
    with get_conn() as conn:
        row = conn.execute("SELECT id FROM bookings WHERE id = ?", (booking_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Booking not found.")
        conn.execute("UPDATE bookings SET status = ? WHERE id = ?", (body.status, booking_id))
        conn.commit()
        row = conn.execute(
            """
            SELECT id, type, passenger_name, email, train_id, train_name,
                   from_station, to_station, departure, arrival, travel_date,
                   seat_class, fare, status, booked_at, pnr
            FROM bookings WHERE id = ?
            """,
            (booking_id,),
        ).fetchone()
    return _row_to_booking(dict(row))


# --- Static: SDK stubs + SPA ---

if SDK_DIR.is_dir():
    app.mount("/sdk", StaticFiles(directory=str(SDK_DIR)), name="sdk")


@app.get("/")
def index() -> FileResponse:
    index_path = PROJECT_ROOT / "index.html"
    if not index_path.is_file():
        raise HTTPException(status_code=404, detail="index.html not found")
    return FileResponse(index_path)
