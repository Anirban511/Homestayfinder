"""Add sample listings so a new site isn't empty: python seed_demo.py

Safe to run twice. Every title starts with "Sample:" so visitors can tell.
"""
import secrets

from sqlalchemy.orm import Session

from app.database import Base, SessionLocal, engine
from app.models import Place, User
from app.security import hash_password

HOST_EMAIL = "demo-host@example.com"

# title, address, price per night in USD, max guests
SAMPLES = [
    ("Sample: Garden studio", "Indiranagar, Bangalore", 35, 2),
    ("Sample: Family flat", "Koramangala, Bangalore", 60, 5),
    ("Sample: Sea-view room", "Candolim, Goa", 45, 2),
    ("Sample: Hill cottage", "Darjeeling, West Bengal", 40, 4),
    ("Sample: Lakeside homestay", "Udaipur, Rajasthan", 55, 3),
]


def seed(db: Session) -> int:
    """Create the sample listings and return how many were added."""
    if db.query(User).filter(User.email == HOST_EMAIL).first():
        return 0
    # A random password nobody knows: the account only exists to own the samples.
    host = User(name="Demo Host", email=HOST_EMAIL,
                password=hash_password(secrets.token_urlsafe(32)))
    db.add(host)
    db.flush()
    db.add_all(Place(owner_id=host.id, title=title, address=address, price=price,
                     max_guests=guests,
                     description="A sample listing for trying the site. It is not a real property.")
               for title, address, price, guests in SAMPLES)
    db.commit()
    return len(SAMPLES)


if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as session:
        print(f"Added {seed(session)} sample listings.")
