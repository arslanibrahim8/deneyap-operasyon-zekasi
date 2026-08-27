"""Dogrulanmis kaynak havuzu: belge + parca.

Belge SILINMEZ, surumlenir. Eski surum aktif=false ve gecerli_bitis ile pasife
alinir. Asistan yalnizca aktif ve tarihi gecerli belgelerin parcalarindan uretir —
yanlis donemin kilavuzundan cevap vermeyi engelleyen sey budur.
"""

from __future__ import annotations

from datetime import date

from pgvector.sqlalchemy import Vector
from sqlalchemy import Boolean, Date, ForeignKey, Index, Integer, String, Text, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.temel import Taban

# .env icindeki EMBEDDING_BOYUTU ile ayni olmali. Degisirse YENI migration uretilir,
# mevcut olan duzenlenmez.
EMBEDDING_BOYUTU = 1024


class Belge(Taban):
    __tablename__ = "belge"
    __table_args__ = (
        Index("ix_belge_gecerli", "baglam_id", "aktif", "gecerli_baslangic", "gecerli_bitis"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    ad: Mapped[str] = mapped_column(String(255), nullable=False)
    baglam_id: Mapped[int] = mapped_column(
        ForeignKey("baglam.id", ondelete="RESTRICT"), nullable=False
    )
    surum: Mapped[str] = mapped_column(String(32), nullable=False)
    gecerli_baslangic: Mapped[date] = mapped_column(Date, nullable=False)
    gecerli_bitis: Mapped[date | None] = mapped_column(Date, nullable=True)
    aktif: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))

    parcalar: Mapped[list[Parca]] = relationship(
        back_populates="belge", cascade="all, delete-orphan"
    )


class Parca(Taban):
    """Belgenin baslik farkindali bolumlenmis parcasi. Atif buraya yapilir."""

    __tablename__ = "parca"

    id: Mapped[int] = mapped_column(primary_key=True)
    belge_id: Mapped[int] = mapped_column(
        ForeignKey("belge.id", ondelete="CASCADE"), nullable=False, index=True
    )
    metin: Mapped[str] = mapped_column(Text, nullable=False)
    # Parcanin ait oldugu BOLUM basligi. Dizin bunu metinle birlikte indeksler
    # (getirme.py); kolon olmadan calisma zamaninda bos geciliyor ve "BASVURU",
    # "DEGERLENDIRME" gibi baslikta gecen konular hic aranamiyordu — olcum
    # kosumu dosyadan okudugu icin basligi goruyor, canli sistem gormuyordu.
    baslik: Mapped[str] = mapped_column(String(255), nullable=False, server_default=text("''"))
    madde_no: Mapped[str | None] = mapped_column(String(32), nullable=True)
    sayfa: Mapped[int | None] = mapped_column(Integer, nullable=True)
    # pgvector. ivfflat indeksi migration'da elle eklenir; autogenerate kacirir.
    embedding: Mapped[list[float] | None] = mapped_column(Vector(EMBEDDING_BOYUTU), nullable=True)

    belge: Mapped[Belge] = relationship(back_populates="parcalar")
