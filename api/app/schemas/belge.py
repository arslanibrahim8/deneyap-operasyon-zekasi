"""Kaynak kutuphanesi semalari — V1."""

from __future__ import annotations

from datetime import date

from pydantic import BaseModel, Field


class BelgeYukleme(BaseModel):
    ad: str = Field(min_length=1, max_length=255)
    baglam_id: int
    surum: str = Field(min_length=1, max_length=32)
    gecerli_baslangic: date
    gecerli_bitis: date | None = None
    # Basliga gore bolumlenecek ham metin
    metin: str = Field(min_length=1)


class BelgeGuncelleme(BaseModel):
    """Pasife alma: eski surum silinmez, aktif=false yapilir."""

    aktif: bool | None = None
    gecerli_bitis: date | None = None


class BelgeYaniti(BaseModel):
    id: int
    ad: str
    baglam_id: int
    surum: str
    gecerli_baslangic: date
    gecerli_bitis: date | None
    aktif: bool
    parca_sayisi: int
