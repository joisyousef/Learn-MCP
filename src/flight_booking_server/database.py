"""SQLite persistence for bookings. The database is created on first use."""

import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator
from uuid import uuid4

# Override this in tests, or set FLIGHT_BOOKING_DB in your environment.
DB_PATH = Path(os.getenv("FLIGHT_BOOKING_DB", "data/bookings.db"))


@contextmanager
def _connection() -> Iterator[sqlite3.Connection]:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    try:
        yield connection
        connection.commit()
    finally:
        connection.close()


def initialize_database() -> None:
    """Create the bookings table if it does not exist yet."""
    with _connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS bookings (
                booking_id TEXT PRIMARY KEY,
                flight_id TEXT NOT NULL,
                passenger_name TEXT NOT NULL,
                status TEXT NOT NULL CHECK (status IN ('confirmed', 'cancelled')),
                created_at TEXT NOT NULL
            )
            """
        )


def create_booking(flight_id: str, passenger_name: str) -> dict[str, str]:
    initialize_database()
    booking = {
        "booking_id": f"BK-{uuid4().hex[:10].upper()}",
        "flight_id": flight_id,
        "passenger_name": passenger_name,
        "status": "confirmed",
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    with _connection() as connection:
        connection.execute(
            """
            INSERT INTO bookings (booking_id, flight_id, passenger_name, status, created_at)
            VALUES (:booking_id, :flight_id, :passenger_name, :status, :created_at)
            """,
            booking,
        )
    return booking


def get_booking(booking_id: str) -> dict[str, str] | None:
    initialize_database()
    with _connection() as connection:
        row = connection.execute(
            "SELECT * FROM bookings WHERE booking_id = ?", (booking_id,)
        ).fetchone()
    return dict(row) if row else None


def update_booking(
    booking_id: str,
    *,
    flight_id: str | None = None,
    status: str | None = None,
) -> dict[str, str] | None:
    """Update a booking and return its new state, or None if it does not exist."""
    initialize_database()
    with _connection() as connection:
        if flight_id is not None:
            connection.execute(
                "UPDATE bookings SET flight_id = ? WHERE booking_id = ?",
                (flight_id, booking_id),
            )
        if status is not None:
            connection.execute(
                "UPDATE bookings SET status = ? WHERE booking_id = ?",
                (status, booking_id),
            )
        row = connection.execute(
            "SELECT * FROM bookings WHERE booking_id = ?", (booking_id,)
        ).fetchone()
    return dict(row) if row else None
