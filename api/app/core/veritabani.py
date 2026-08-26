"""Veritabani baglantisi ve oturum yonetimi."""

from __future__ import annotations

from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import ayarlar

motor = create_engine(ayarlar().database_url, pool_pre_ping=True, future=True)
OturumUret = sessionmaker(bind=motor, autoflush=False, expire_on_commit=False, future=True)


def oturum_al() -> Iterator[Session]:
    """FastAPI dependency. Istek basina bir oturum; transaction siniri servistedir."""
    oturum = OturumUret()
    try:
        yield oturum
    finally:
        oturum.close()
