"""Gorev cekirdegi: sablon, gorev, kriter, olay, risk skoru.

Alti zorunlu maddenin govdesi. Alan adlari 10-veri-modeli.md'den sapmaz.
"""

from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import Boolean, Date, ForeignKey, Index, Integer, String, Text, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.domain.enums import Durum, Kaynak, OlayTipi, Oncelik
from app.models.temel import Taban, enum_kisiti, zaman_kolonu


class GorevSablonu(Taban):
    """Yonetim ekrani yok; uc hazir sablon seed'den gelir."""

    __tablename__ = "gorev_sablonu"

    id: Mapped[int] = mapped_column(primary_key=True)
    ad: Mapped[str] = mapped_column(String(160), nullable=False)
    # [{metin, zorunlu}] — sablondan uretilen gorevin kriterleri
    varsayilan_kriterler: Mapped[list] = mapped_column(
        JSONB, nullable=False, server_default=text("'[]'::jsonb")
    )
    varsayilan_sure: Mapped[int] = mapped_column(Integer, nullable=False)  # gun


class Gorev(Taban):
    """Coklu il atamasi: il basina BIR satir. Coklu-il alani yoktur.

    Boylece durum makinesi, termin ve risk skoru il bazinda bagimsiz isler
    (kabul kriteri 3.2).
    """

    __tablename__ = "gorev"
    __table_args__ = (
        enum_kisiti("durum", Durum, "ck_gorev_durum"),
        enum_kisiti("oncelik", Oncelik, "ck_gorev_oncelik"),
        enum_kisiti("kaynak", Kaynak, "ck_gorev_kaynak"),
        Index("ix_gorev_kapsam", "birim_id", "durum", "termin"),
        Index("ix_gorev_sorumlu", "sorumlu_id", "durum"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    baslik: Mapped[str] = mapped_column(String(255), nullable=False)
    aciklama: Mapped[str] = mapped_column(Text, nullable=False, server_default=text("''"))
    sorumlu_id: Mapped[int] = mapped_column(
        ForeignKey("kullanici.id", ondelete="RESTRICT"), nullable=False
    )
    birim_id: Mapped[int] = mapped_column(
        ForeignKey("birim.id", ondelete="RESTRICT"), nullable=False
    )
    baglam_id: Mapped[int] = mapped_column(
        ForeignKey("baglam.id", ondelete="RESTRICT"), nullable=False
    )
    oncelik: Mapped[str] = mapped_column(String(16), nullable=False)
    termin: Mapped[date] = mapped_column(Date, nullable=False)
    # Dogrudan UPDATE edilmez; yalnizca app/domain/durum_makinesi.py uzerinden degisir.
    durum: Mapped[str] = mapped_column(String(16), nullable=False)
    kaynak: Mapped[str] = mapped_column(String(16), nullable=False)
    olusturma_zamani: Mapped[datetime] = zaman_kolonu(
        nullable=False, server_default=text("now()")
    )

    sorumlu: Mapped["object"] = relationship("Kullanici", lazy="joined")
    birim: Mapped["object"] = relationship("Birim", lazy="joined")
    kriterler: Mapped[list["GorevKriteri"]] = relationship(
        back_populates="gorev", cascade="all, delete-orphan", lazy="selectin"
    )


class GorevKriteri(Taban):
    """Kabul kriterleri — kapanis kalite kapisinin dayanagi (kriter 5.4)."""

    __tablename__ = "gorev_kriteri"

    id: Mapped[int] = mapped_column(primary_key=True)
    gorev_id: Mapped[int] = mapped_column(
        ForeignKey("gorev.id", ondelete="CASCADE"), nullable=False, index=True
    )
    metin: Mapped[str] = mapped_column(Text, nullable=False)
    zorunlu: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))
    karsilandi: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))
    gerekce: Mapped[str | None] = mapped_column(Text, nullable=True)

    gorev: Mapped[Gorev] = relationship(back_populates="kriterler")


class GorevOlayi(Taban):
    """Denetim izi. APPEND-ONLY.

    UPDATE ve DELETE veritabani tetikleyicisi ile engellenir (kabul kriteri 4.2);
    kodda metot bulunmamasi yetmez. Tetikleyici migration'da elle yazilir —
    autogenerate bunu kacirir.

    Gorev silinse bile denetim izi kalir: ondelete RESTRICT.
    """

    __tablename__ = "gorev_olayi"
    __table_args__ = (
        enum_kisiti("tip", OlayTipi, "ck_gorev_olayi_tip"),
        Index("ix_gorev_olayi_gorev", "gorev_id", text("zaman DESC")),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    gorev_id: Mapped[int] = mapped_column(
        ForeignKey("gorev.id", ondelete="RESTRICT"), nullable=False
    )
    tip: Mapped[str] = mapped_column(String(32), nullable=False)
    eski_durum: Mapped[str | None] = mapped_column(String(16), nullable=True)
    yeni_durum: Mapped[str | None] = mapped_column(String(16), nullable=True)
    aciklama: Mapped[str | None] = mapped_column(Text, nullable=True)
    # NULL = sistem (zamanlanmis is). Kriter 6.1'in "kullanici isaretlemesiyle degil" kismi.
    aktor_id: Mapped[int | None] = mapped_column(
        ForeignKey("kullanici.id", ondelete="RESTRICT"), nullable=True
    )
    zaman: Mapped[datetime] = zaman_kolonu(nullable=False, server_default=text("now()"))


class RiskSkoru(Taban):
    """Gerekce metni ZORUNLU. Kara kutu skor kabul edilmez (kriter 6.4)."""

    __tablename__ = "risk_skoru"

    gorev_id: Mapped[int] = mapped_column(
        ForeignKey("gorev.id", ondelete="CASCADE"), primary_key=True
    )
    skor: Mapped[int] = mapped_column(Integer, nullable=False)
    gerekce_metni: Mapped[str] = mapped_column(Text, nullable=False)
    hesap_zamani: Mapped[datetime] = zaman_kolonu(nullable=False, server_default=text("now()"))
