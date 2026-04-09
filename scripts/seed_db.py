"""
Seed the database with a test user and a sample watchlist.

Usage:
    python scripts/seed_db.py
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import settings
from app.core.security import hash_password
from app.db.base import Base
from app.models.user import User
from app.models.watchlist import Watchlist, WatchlistSymbol
# test
engine = create_engine(settings.sync_database_url)
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)
session = Session()

# Create test user
existing = session.query(User).filter_by(email="dev@finanalyst.io").first()
if not existing:
    user = User(
        email="dev@finanalyst.io",
        hashed_password=hash_password("devpassword123"),
        full_name="Dev User",
    )
    session.add(user)
    session.flush()

    wl = Watchlist(user_id=user.id, name="Tech Giants")
    session.add(wl)
    session.flush()

    for sym in ["AAPL", "MSFT", "GOOGL", "NVDA", "TSLA"]:
        session.add(WatchlistSymbol(watchlist_id=wl.id, symbol=sym))

    session.commit()
    print("Created dev user: dev@finanalyst.io / devpassword123")
else:
    print("Dev user already exists — skipping seed")

session.close()
