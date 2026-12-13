"""Load demo data: one admin, one user and a handful of upcoming events.

Run from the backend folder:  python seed.py
"""
from datetime import datetime, timedelta, timezone

from sqlalchemy import select

from app.database import Base, SessionLocal, engine
from app.models import Event, User
from app.security import hash_password

DEMO_USERS = [
    ("Admin", "admin@tickets.dev", "admin123", "admin"),
    ("Demo User", "user@tickets.dev", "user1234", "user"),
]

now = datetime.now(timezone.utc).replace(tzinfo=None, minute=0, second=0, microsecond=0)
DEMO_EVENTS = [
    ("NEON-NIGHTS", "Neon Nights Electronic Festival", "Jio World Garden, Mumbai", "concert", 6, 3499, 250),
    ("PYDEV-27", "Python Developers Conference 2027", "NIMHANS Convention Centre, Bengaluru", "conference", 12, 1800, 400),
    ("T20-OPENER", "T20 League Season Opener", "M. Chinnaswamy Stadium, Bengaluru", "sports", 20, 2500, 1200),
    ("HAMLET-BLR", "Hamlet — A Modern Retelling", "Ranga Shankara, Bengaluru", "theatre", 9, 600, 3),
    ("LAUGH-RIOT", "Laugh Riot Stand-up Night", "Kalamandira, Mysuru", "comedy", 15, 999, 0),
    ("REACT-SUMMIT", "React India Summit", "Goa Marriott Resort", "conference", 30, 4500, 150),
]


def run():
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        for name, email, password, role in DEMO_USERS:
            if not db.scalar(select(User).where(User.email == email)):
                db.add(User(name=name, email=email, password_hash=hash_password(password), role=role))
        for code, name, venue, category, days, price, seats in DEMO_EVENTS:
            if not db.scalar(select(Event).where(Event.code == code)):
                db.add(Event(code=code, name=name, venue=venue, category=category,
                             starts_at=now + timedelta(days=days, hours=2), price=price, seats_available=seats))
        db.commit()
    print("Seeded demo data. Admin: admin@tickets.dev / admin123 · User: user@tickets.dev / user1234")


if __name__ == "__main__":
    run()
