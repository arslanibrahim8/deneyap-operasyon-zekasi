"""Rapor semalari — yonetici sekmesi."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class DurumDagilimi(BaseModel):
    bekliyor: int = 0
    devam_ediyor: int = 0
    tamamlandi: int = 0
    gecikti: int = 0


class IlRiski(BaseModel):
    """Il bazinda toplulastirilmis risk.

    Metrikler UYDURULMAZ: hepsi gorev tablosundan sayilir. Devralinan surumdeki
    "eksik kit orani", "atanmamis egitmen" gibi alanlar bu urunun veri modelinde
    yok; karsiligi olan gercek olculer kullanildi.
    """

    birim_id: int
    il: str
    acik_gorev: int
    geciken_gorev: int
    riskli_gorev: int
    ortalama_gecikme_gun: float
    gecikme_orani: float
    risk_skoru: int
    seviye: str
    gerekce: str


class BrifingMaddesi(BaseModel):
    baslik: str
    icerik: str


class OzetRaporu(BaseModel):
    bugun: datetime
    toplam_gorev: int
    durum_dagilimi: DurumDagilimi
    tamamlanma_orani: float
    geciken: int
    yaklasan_termin: int
    riskli: int
    acik_devir: int
    en_riskli_iller: list[IlRiski]
    brifing: list[BrifingMaddesi]


class DenetimSatiri(BaseModel):
    id: int
    gorev_id: int
    gorev_basligi: str
    il: str
    tip: str
    eski_durum: str | None
    yeni_durum: str | None
    aciklama: str | None
    aktor_ad: str
    zaman: datetime


class IcerikBoslugu(BaseModel):
    """Kaynak havuzunun cevap veremedigi konular.

    Bilgi yoneticisine "hangi kilavuzu yazmali" sorusunun somut cevabi.
    """

    terim: str
    kez: int
    ornek_soru: str


class IcerikBoslugRaporu(BaseModel):
    toplam_soru: int
    devredilen: int
    devir_orani: float
    bosluklar: list[IcerikBoslugu]
    celiskiler: list[dict]
