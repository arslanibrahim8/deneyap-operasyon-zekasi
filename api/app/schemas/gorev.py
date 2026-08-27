"""Gorev semalari — madde 3, 4, 5, 6."""

from __future__ import annotations

from datetime import date, datetime

from pydantic import BaseModel, Field

from app.domain.enums import Durum, Kaynak, OlayTipi, Oncelik, RiskKarari


class KriterGirdisi(BaseModel):
    metin: str = Field(min_length=1)
    zorunlu: bool = False


class GorevOlusturma(BaseModel):
    """Tek formda: baslik, aciklama, sorumlu, il, oncelik, termin (kriter 3.1).

    `iller` verilirse il basina BIR gorev satiri yaratilir (kriter 3.2, 81 il senaryosu).
    Verilmezse `birim_id` + `sorumlu_id` ile tek gorev yaratilir.
    """

    baslik: str = Field(min_length=1, max_length=255)
    aciklama: str = ""
    baglam_id: int
    oncelik: Oncelik
    termin: date
    kaynak: Kaynak = Kaynak.MANUEL
    kriterler: list[KriterGirdisi] = []

    birim_id: int | None = None
    sorumlu_id: int | None = None
    iller: list[str] | None = None


class GorevGuncelleme(BaseModel):
    """durum bu endpoint'te KABUL EDILMEZ; yalnizca /durum ucundan degisir."""

    baslik: str | None = Field(default=None, min_length=1, max_length=255)
    aciklama: str | None = None
    oncelik: Oncelik | None = None
    termin: date | None = None


class DurumGecisiIstegi(BaseModel):
    yeni_durum: Durum
    aciklama: str | None = None


class KriterGuncelleme(BaseModel):
    karsilandi: bool
    gerekce: str | None = None


class KriterYaniti(BaseModel):
    id: int
    metin: str
    zorunlu: bool
    karsilandi: bool
    gerekce: str | None


class GorevOzeti(BaseModel):
    """Pano satiri: hangi gorev kimde, hangi durumda, kac gun gecti (kriter 4.3)."""

    id: int
    baslik: str
    sorumlu_id: int
    sorumlu_ad: str
    birim_id: int
    il: str
    baglam_id: int
    oncelik: Oncelik
    termin: date
    durum: Durum
    kaynak: Kaynak
    # Termine kalan (+) veya gecen (-) gun sayisi
    gun_farki: int
    yaklasan_termin: bool
    riskli: bool
    risk_skoru: int | None = None


class GorevDetayi(GorevOzeti):
    aciklama: str
    olusturma_zamani: datetime
    kriterler: list[KriterYaniti]


class OlayYaniti(BaseModel):
    """Zaman cizelgesi: kim, ne zaman, ne yapti (kriter 4.1)."""

    id: int
    tip: OlayTipi
    eski_durum: Durum | None
    yeni_durum: Durum | None
    aciklama: str | None
    aktor_id: int | None
    aktor_ad: str  # aktor_id NULL ise "Sistem"
    zaman: datetime


class RiskYaniti(BaseModel):
    gorev_id: int
    skor: int
    # Kara kutu skor kabul edilmez: okunabilir cumle (kriter 6.4)
    gerekce_metni: str
    hesap_zamani: datetime | None


class RiskKarariIstegi(BaseModel):
    """Koordinatorun skora verdigi yanit. Gerekce ZORUNLU.

    Skoru gerekcesiz uretmiyoruz; skora gerekcesiz karar da verilmez. Denetim
    izinde "sistem sunu onerdi, insan sunu dedi, cunku..." okunabilmeli.
    """

    karar: RiskKarari
    gerekce: str = Field(min_length=3)


class SablonYaniti(BaseModel):
    id: int
    ad: str
    varsayilan_kriterler: list[KriterGirdisi]
    varsayilan_sure: int


class SablondanGorev(BaseModel):
    sablon_id: int
    baglam_id: int
    iller: list[str]
    termin: date | None = None  # verilmezse sablonun varsayilan_sure'si kullanilir
    oncelik: Oncelik = Oncelik.ORTA


class GorevTaslagi(BaseModel):
    """Kapi 1'de DONDURULAN sema. Alan adlari degismez.

    `gerekce` V1'de EKLENDI; dondurulan alanlarin adi ve anlami degismedi.
    Gerekcesiz oneri gosterilmez: merkez operasyon onceligin ve terminin NEDEN
    o oldugunu gormeden duzeltemez.
    """

    baslik: str
    aciklama: str
    iller: list[str]
    oncelik: Oncelik
    onerilen_termin: date
    kriterler: list[KriterGirdisi]
    gerekce: str = ""


class TaslakYaniti(BaseModel):
    """HICBIR SEY KAYDEDILMEDI. Kaydetme POST /gorevler/toplu ile yapilir."""

    kaydedilmedi: bool = True
    taslaklar: list[GorevTaslagi]


class GenelgeIstegi(BaseModel):
    metin: str = Field(min_length=20)
    baglam_id: int


class TopluGorevIstegi(BaseModel):
    baglam_id: int
    taslaklar: list[GorevTaslagi]
