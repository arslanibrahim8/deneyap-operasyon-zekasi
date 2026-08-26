"""baglam — program / yarisma ayrimi ve donem."""

from __future__ import annotations

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.domain.enums import BaglamTuru
from app.models.temel import Taban, enum_kisiti


class Baglam(Taban):
    __tablename__ = "baglam"
    __table_args__ = (enum_kisiti("tur", BaglamTuru, "ck_baglam_tur"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    tur: Mapped[str] = mapped_column(String(16), nullable=False)
    ad: Mapped[str] = mapped_column(String(160), nullable=False)
    donem: Mapped[str] = mapped_column(String(32), nullable=False)
