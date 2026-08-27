"""bildirim — uygulama ici bildirim (kabul kriteri 6.3).

NOT: Bu tablo MVP dokumanindaki 14 tabloluk listede YOK, ama kriter 6.3
"ilgili kullaniciya uygulama ici bildirim dusuyor ve tiklaninca goreve gidiyor"
diyor. Kriteri karsilamak icin gerekli; 10-veri-modeli.md'ye gerekcesiyle eklendi.

Kapsam BIRIM degil KULLANICI bazlidir: merkez birimi olmak baskasinin
bildirimini okuma hakki vermez.
"""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import Boolean, ForeignKey, Index, String, Text, text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.temel import Taban, zaman_kolonu


class Bildirim(Taban):
    __tablename__ = "bildirim"
    __table_args__ = (Index("ix_bildirim_kullanici", "kullanici_id", "okundu"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    kullanici_id: Mapped[int] = mapped_column(
        ForeignKey("kullanici.id", ondelete="CASCADE"), nullable=False
    )
    # Tiklaninca gidilecek gorev
    gorev_id: Mapped[int] = mapped_column(
        ForeignKey("gorev.id", ondelete="CASCADE"), nullable=False
    )
    tip: Mapped[str] = mapped_column(String(32), nullable=False)  # yaklasan_termin | gecikti
    metin: Mapped[str] = mapped_column(Text, nullable=False)
    okundu: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))
    zaman: Mapped[datetime] = zaman_kolonu(nullable=False, server_default=text("now()"))
