"""birim — kapsam kilidinin dayanagi."""

from __future__ import annotations

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.domain.enums import BirimTuru
from app.models.temel import Taban, enum_kisiti


class Birim(Taban):
    __tablename__ = "birim"
    __table_args__ = (enum_kisiti("tur", BirimTuru, "ck_birim_tur"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    il: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)
    # 'il' -> yalnizca kendi gorevleri, 'merkez' -> 81 ilin tamami
    tur: Mapped[str] = mapped_column(String(16), nullable=False)
