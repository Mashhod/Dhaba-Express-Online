"""The database: one engine for the app, one session per request. (Milestone 1)

Docs: https://fastapi.tiangolo.com/tutorial/sql-databases/
"""

import logging
from pathlib import Path
from typing import Annotated

from fastapi import Depends
from sqlmodel import Session, SQLModel, create_engine, select

from app.config import get_settings
from app.models import MENU, Dish

log = logging.getLogger(__name__)

# READY: ONE engine for the whole app. SQLite needs check_same_thread=False with FastAPI.
settings = get_settings()
connect_args = {"check_same_thread": False} if settings.database_url.startswith("sqlite") else {}
engine = create_engine(settings.database_url, connect_args=connect_args)


def init_db() -> None:
    """Runs once when the app starts (a lifespan dependency in main.py)."""
    # 1. A SQLite file? Make its folder first.
    db_path = Path(settings.database_url.removeprefix("sqlite:///"))
    db_path.parent.mkdir(parents=True, exist_ok=True)

    # 2. Make all the tables
    SQLModel.metadata.create_all(engine)

    # 3. Open a Session and add menu dishes
    with Session(engine) as session:
        dishes = [Dish(**row) for row in MENU]
        session.add_all(dishes)
        session.commit()

    # 4. Log one INFO line
    log.info(f"Saved the menu: {len(MENU)} dishes")


def get_session():
    """A dependency with yield: one session per request, always closed afterwards."""
    with Session(engine) as session:
        yield session


SessionDep = Annotated[Session, Depends(get_session)]
