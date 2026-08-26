"""Deklaratif taban ve ortak yardimcilar.

Enum'lar native PostgreSQL tipi olarak DEGIL, String + CheckConstraint olarak
saklanir. Sebep: ALTER TYPE ... ADD VALUE geri alinamaz, yani downgrade() yazilamaz.
Deger listesi app/domain/enums.py'den okunur, koda ikinci kez gomulmez.
"""

from __future__ import annotations

from datetime import UTC, datetime
from enum import StrEnum

from sqlalchemy import CheckConstraint, DateTime
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Taban(DeclarativeBase):
    """Tum modellerin miras aldigi deklaratif taban.

    Alembic autogenerate Taban.metadata uzerinden calisir (alembic/env.py).
    Yeni model bu sinifi miras alir; baska bir kayit adimi yoktur.
    """


def enum_kisiti(kolon: str, enum_sinifi: type[StrEnum], ad: str) -> CheckConstraint:
    """Kolonun yalnizca enum degerlerini kabul etmesini garanti eder."""
    degerler = ", ".join(f"'{u.value}'" for u in enum_sinifi)
    return CheckConstraint(f"{kolon} IN ({degerler})", name=ad)


def simdi_utc() -> datetime:
    return datetime.now(UTC)


def zaman_kolonu(**kw: object) -> Mapped[datetime]:
    """timestamptz kolonu. Zaman her yerde UTC saklanir."""
    return mapped_column(DateTime(timezone=True), **kw)  # type: ignore[arg-type]


__all__ = ["Taban", "enum_kisiti", "simdi_utc", "zaman_kolonu"]
