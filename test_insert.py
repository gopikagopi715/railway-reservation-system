import asyncio
from backend.db import get_conn, init_db
init_db()

with get_conn() as conn:
    print("Before insert:")
    print(conn.execute("SELECT COUNT(*) as c FROM bookings").fetchone())

    conn.execute(
        """
        INSERT INTO bookings (
            type, passenger_name, email, train_id, train_name,
            from_station, to_station, departure, arrival, travel_date,
            seat_class, fare, status, booked_at, pnr
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            "booking", "John Doe", "john@example.com", "T1", "Express",
            "A", "B", "10:00", "12:00", "2026-05-01",
            "Sleeper", 100.0, "confirmed", "now", "PNR123"
        )
    )
    conn.commit()

    print("After insert:")
    print(conn.execute("SELECT COUNT(*) as c FROM bookings").fetchone())

with get_conn() as conn:
    print("New connection check:")
    print(conn.execute("SELECT COUNT(*) as c FROM bookings").fetchone())
