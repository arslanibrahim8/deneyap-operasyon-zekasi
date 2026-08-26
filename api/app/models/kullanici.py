"""kullanici — her kullanici bir birime baglidir (kabul kriteri 2.1)."""

from __future__ import annotations

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.domain.enums import Rol
from app.models.birim import Birim
from app.models.temel import Taban, enum_kisiti


class Kullanici(Taban):
    __tablename__ = "kullanici"
    __table_args__ = (enum_kisiti("rol", Rol, "ck_kullanici_rol"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    ad: Mapped[str] = mapped_column(String(128), nullable=False)
    eposta: Mapped[str] = mapped_column(String(160), nullable=False, unique=True)
    parola_ozeti: Mapped[str] = mapped_column(String(255), nullable=False)
    rol: Mapped[str] = mapped_column(String(32), nullable=False)
    # NOT NULL — kabul kriteri 2.1 bunu sart kosuyor
    birim_id: Mapped[int] = mapped_column(
        ForeignKey("birim.id", ondelete="RESTRICT"), nullable=False, index=True
    )

    birim: Mapped[Birim] = relationship(lazy="joined")
