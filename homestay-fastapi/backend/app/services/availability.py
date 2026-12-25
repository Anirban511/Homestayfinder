"""Date availability: only confirmed (paid) bookings hold a place's dates."""
from datetime import datetime

from sqlalchemy.orm import Session

from app.models import Booking


def dates_taken(db: Session, place_id: int, check_in: datetime, check_out: datetime) -> bool:
    # Half-open ranges: one guest may check in on the day another checks out.
    return db.query(Booking.id).filter(
        Booking.place_id == place_id,
        Booking.status == "confirmed",
        Booking.check_in < check_out,
        Booking.check_out > check_in,
    ).first() is not None
