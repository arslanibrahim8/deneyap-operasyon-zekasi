"""Asistan katmani: soru, yanit, atif, devir.

Yanit vermeme politikasi: guven esigin altindaysa metin URETILMEZ,
durum 'devredildi' olur ve devir kuyruguna dusar. Kaynaksiz tek cumle
uretilmez — urunun en guclu iddiasi budur.
"""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import Boolean, Float, ForeignKey, String, Text, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.domain.enums import YanitDurumu
from app.models.temel import Taban, enum_kisiti, zaman_kolonu


class Soru(Taban):
    __tablename__ = "soru"

    id: Mapped[int] = mapped_column(primary_key=True)
    gorev_id: Mapped[int] = mapped_column(
        ForeignKey("gorev.id", ondelete="CASCADE"), nullable=False, index=True
    )
    kullanici_id: Mapped[int] = mapped_column(
        ForeignKey("kullanici.id", ondelete="RESTRICT"), nullable=False
    )
    # KVKK: yazma aninda maskelenmis metin saklanir; ham metin diske hic yazilmaz.
    metin: Mapped[str] = mapped_column(Text, nullable=False)
    zaman: Mapped[datetime] = zaman_kolonu(nullable=False, server_default=text("now()"))


class Yanit(Taban):
    __tablename__ = "yanit"
    __table_args__ = (enum_kisiti("durum", YanitDurumu, "ck_yanit_durum"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    soru_id: Mapped[int] = mapped_column(
        ForeignKey("soru.id", ondelete="CASCADE"), nullable=False, unique=True
    )
    # durum='devredildi' iken bos string. Kaynaksiz metin uretilmez.
    metin: Mapped[str] = mapped_column(Text, nullable=False, server_default=text("''"))
    guven: Mapped[float] = mapped_column(Float, nullable=False)
    durum: Mapped[str] = mapped_column(String(16), nullable=False)

    atiflar: Mapped[list["Atif"]] = relationship(
        back_populates="yanit", cascade="all, delete-orphan", lazy="selectin"
    )


class Atif(Taban):
    """Her iddiaya atif. Birlesik birincil anahtar."""

    __tablename__ = "atif"

    yanit_id: Mapped[int] = mapped_column(
        ForeignKey("yanit.id", ondelete="CASCADE"), primary_key=True
    )
    parca_id: Mapped[int] = mapped_column(
        ForeignKey("parca.id", ondelete="RESTRICT"), primary_key=True
    )

    yanit: Mapped[Yanit] = relationship(back_populates="atiflar")
    parca: Mapped["object"] = relationship("Parca", lazy="joined")


class Devir(Taban):
    """Yanitlanamayan sorularin koordinator kuyrugu."""

    __tablename__ = "devir"

    id: Mapped[int] = mapped_column(primary_key=True)
    soru_id: Mapped[int] = mapped_column(
        ForeignKey("soru.id", ondelete="CASCADE"), nullable=False, unique=True
    )
    atanan_id: Mapped[int | None] = mapped_column(
        ForeignKey("kullanici.id", ondelete="RESTRICT"), nullable=True
    )
    cevap: Mapped[str | None] = mapped_column(Text, nullable=True)
    sss_adayi_mi: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=text("false")
    )
