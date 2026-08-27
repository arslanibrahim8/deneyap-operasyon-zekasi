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

    Son iki alan V1'de EKLENDI; dondurulan dort alanin adi ve anlami degismedi.
    Ikisi de yanit metni DEGIL: biri devrin gerekcesi, digeri surum uyarisi.
    Devir gerekcesini `metin` icine yazmak "kaynaksiz metin uretilmez" kuralini
    delerdi — bu yuzden ayri alan.
    """

    metin: str
    guven: float
    atiflar: list[AtifYaniti]
    durum: YanitDurumu
    devir_gerekcesi: str | None = None
    celiski_uyarisi: str | None = None
    # "alinti" = kaynagin kendi cumlesi · "model" = yerel model yeniden ifade etti
    # VE mekanik dayanak kontrolunden gecti. Arayuz rozetle gosterir.
    uretim_yolu: str = "alinti"
    # Model ciktisinin kaynakta karsiligi olan terim orani (0..1).
    dayanak_orani: float | None = None


class SoruGecmisiYaniti(BaseModel):
    """Gorev ekraninda soru-yanit gecmisi."""

    soru_id: int
    soru: str
    soran: str
    zaman: datetime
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
