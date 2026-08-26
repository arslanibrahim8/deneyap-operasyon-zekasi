"""Asistan semalari — V1."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field

from app.domain.enums import YanitDurumu


class SoruIstegi(BaseModel):
    metin: str = Field(min_length=3)


class AtifYaniti(BaseModel):
    """Tiklanabilir referans: hangi belge, hangi madde, hangi sayfa."""

    belge: str
    madde: str | None
    sayfa: int | None
    parca_id: int


class AsistanYaniti(BaseModel):
    """Kapi 1'de DONDURULAN sema. Alan adlari degismez.

    durum='devredildi' iken metin bos ve atiflar bostur — kaynaksiz metin uretilmez.
    """

    metin: str
    guven: float
    atiflar: list[AtifYaniti]
    durum: YanitDurumu


class DevirYaniti(BaseModel):
    id: int
    soru_id: int
    soru_metni: str
    gorev_id: int
    gorev_basligi: str
    soran_il: str
    cevap: str | None
    sss_adayi_mi: bool
    zaman: datetime


class DevirCevabi(BaseModel):
    cevap: str = Field(min_length=1)
    sss_adayi_mi: bool = False
