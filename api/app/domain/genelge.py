"""Genelge metninden gorev taslagi uretimi — V1.

Bu modul sqlalchemy ve fastapi import etmez.

INSAN ONAY KAPISI: buradan cikan hicbir sey kaydedilmez. `POST /taslaklar/genelgeden`
taslak listesi doner, merkez operasyon tabloda duzeltir, sonra `POST /gorevler/toplu`
ile kalici hale gelir. Iki adim kasten ayridir — model bir sey "olusturmaz", oneri
yapar.

Devralinan surumden uc duzeltme:
  * `oncelik` "normal" donuyordu; enum'da boyle bir deger yok (dusuk/orta/yuksek/kritik).
  * `onerilen_termin` "Tespit Edilen Tarih: 15 Eylül" gibi bir METIN donuyordu;
    arayuz tarih alanina koyamaz. Artik gercek `date`.
  * Hedef birim sabit ["81_il"] idi; metinde gecen il adlari artik taniniyor.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date, timedelta

from app.domain.enums import Oncelik

AYLAR = {
    "ocak": 1,
    "şubat": 2,
    "subat": 2,
    "mart": 3,
    "nisan": 4,
    "mayıs": 5,
    "mayis": 5,
    "haziran": 6,
    "temmuz": 7,
    "ağustos": 8,
    "agustos": 8,
    "eylül": 9,
    "eylul": 9,
    "ekim": 10,
    "kasım": 11,
    "kasim": 11,
    "aralık": 12,
    "aralik": 12,
}

_ISO = re.compile(r"\b(\d{4})-(\d{2})-(\d{2})\b")
_NOKTALI = re.compile(r"\b(\d{1,2})[./](\d{1,2})[./](\d{4})\b")
_UZUN = re.compile(
    r"\b(\d{1,2})\s+(" + "|".join(sorted(AYLAR, key=len, reverse=True)) + r")(?:\s+(\d{4}))?\b",
    re.IGNORECASE,
)

# Aciliyet -> oncelik. Enum disina cikilmaz.
ACILIYET: tuple[tuple[str, Oncelik], ...] = (
    ("ivedilikle", Oncelik.KRITIK),
    ("acilen", Oncelik.KRITIK),
    ("acil", Oncelik.KRITIK),
    ("derhal", Oncelik.KRITIK),
    ("gecikmeksizin", Oncelik.YUKSEK),
    ("önemle", Oncelik.YUKSEK),
    ("onemle", Oncelik.YUKSEK),
    ("öncelikli", Oncelik.YUKSEK),
    ("bilgi için", Oncelik.DUSUK),
    ("bilgilerinize", Oncelik.DUSUK),
)

# Konu -> hazir kabul kriterleri. Kapanis kalite kapisinin girdisi.
KRITER_KALIPLARI: tuple[tuple[tuple[str, ...], tuple[tuple[str, bool], ...]], ...] = (
    (
        ("sayım", "sayim", "malzeme", "kit", "envanter", "demirbaş", "demirbas"),
        (
            ("Fiziksel sayım tutanağı sisteme yüklendi", True),
            ("Eksik/hasarlı malzeme listesi merkeze bildirildi", True),
            ("Sayım sırasında çekilen fotoğraflar eklendi", False),
        ),
    ),
    (
        ("yoklama", "eğitmen", "egitmen", "devam", "ders"),
        (
            ("Eğitmen yoklama çizelgesi onaylandı", True),
            ("Devamsızlık sınırındaki öğrenciler raporlandı", True),
            ("Telafi dersi planı sisteme girildi", False),
        ),
    ),
    (
        ("rapor", "tasarım", "tasarim", "başvuru", "basvuru", "teknofest"),
        (
            ("Rapor dosyası PDF olarak yüklendi", True),
            ("Danışman onayı tamamlandı", True),
            ("Takım listesi güncellendi", False),
        ),
    ),
    (
        ("duyuru", "tanıtım", "tanitim", "paylaş", "paylas", "sosyal medya"),
        (
            ("Duyuru il hesaplarından yayımlandı", True),
            ("Yayın bağlantısı merkeze iletildi", False),
        ),
    ),
)

VARSAYILAN_KRITERLER: tuple[tuple[str, bool], ...] = (
    ("İl sorumlusu nihai inceleme onayını verdi", True),
    ("Faaliyet sonuç raporu sisteme girildi", False),
)

VARSAYILAN_GUN = 14
TUM_ILLER_IPUCLARI = ("tüm iller", "tum iller", "81 il", "bütün iller", "butun iller")


@dataclass(frozen=True)
class TaslakKriter:
    metin: str
    zorunlu: bool


@dataclass(frozen=True)
class GorevTaslagi:
    """Kaydedilmemis oneri. `kaynak` alani yok — kaydedilirken 'genelge' atanir."""

    baslik: str
    aciklama: str
    oncelik: Oncelik
    onerilen_termin: date
    iller: tuple[str, ...]
    kriterler: tuple[TaslakKriter, ...] = field(default_factory=tuple)
    # Onceligin NEDEN o oldugu. Gerekcesiz oneri gosterilmez.
    gerekce: str = ""


def tarih_bul(metin: str, *, bugun: date) -> date | None:
    """Metindeki ilk tarihi bulur. Yil yazilmamissa en yakin gelecek yil secilir."""
    iso = _ISO.search(metin)
    if iso:
        return _guvenli_tarih(int(iso[1]), int(iso[2]), int(iso[3]))

    noktali = _NOKTALI.search(metin)
    if noktali:
        return _guvenli_tarih(int(noktali[3]), int(noktali[2]), int(noktali[1]))

    uzun = _UZUN.search(metin)
    if uzun:
        ay = AYLAR[uzun[2].lower()]
        gun = int(uzun[1])
        if uzun[3]:
            return _guvenli_tarih(int(uzun[3]), ay, gun)
        aday = _guvenli_tarih(bugun.year, ay, gun)
        if aday and aday < bugun:  # "15 Eylül" gecmisse gelecek yili kastediyordur
            return _guvenli_tarih(bugun.year + 1, ay, gun)
        return aday
    return None


def _guvenli_tarih(yil: int, ay: int, gun: int) -> date | None:
    try:
        return date(yil, ay, gun)
    except ValueError:  # 31 Şubat gibi
        return None


def oncelik_bul(metin: str) -> tuple[Oncelik, str]:
    """Onceligi ve GEREKCESINI birlikte doner. Gerekcesiz oneri gosterilmez."""
    kucuk = metin.lower()
    for anahtar, oncelik in ACILIYET:
        if anahtar in kucuk:
            return oncelik, f"metinde “{anahtar}” ifadesi geçiyor"
    return Oncelik.ORTA, "metinde aciliyet ifadesi yok, varsayılan öncelik"


def kriter_bul(metin: str) -> tuple[TaslakKriter, ...]:
    kucuk = metin.lower()
    for anahtarlar, kriterler in KRITER_KALIPLARI:
        if any(a in kucuk for a in anahtarlar):
            return tuple(TaslakKriter(metin=m, zorunlu=z) for m, z in kriterler)
    return tuple(TaslakKriter(metin=m, zorunlu=z) for m, z in VARSAYILAN_KRITERLER)


def il_bul(metin: str, *, tum_iller: tuple[str, ...]) -> tuple[str, ...]:
    """Metinde acikca gecen il adlari; yoksa tum iller.

    "Ankara ve İzmir illerinde" yazan bir genelgeyi 81 ile dagitmak, gorev
    listesini kirletir ve il sorumlusunun kendi listesine guvenini bitirir.
    """
    kucuk = metin.lower()
    if any(ipucu in kucuk for ipucu in TUM_ILLER_IPUCLARI):
        return tum_iller
    gecenler = tuple(il for il in tum_iller if _il_geciyor(kucuk, il))
    return gecenler or tum_iller


def _il_geciyor(kucuk_metin: str, il: str) -> bool:
    """Kelime siniriyla arar: 'Van' aramasi 'vanilya' ile eslesmesin."""
    return re.search(rf"\b{re.escape(il.lower())}\b", kucuk_metin) is not None


def taslak_uret(
    genelge_metni: str, *, bugun: date, tum_iller: tuple[str, ...]
) -> list[GorevTaslagi]:
    """Genelgeyi paragraflara ayirip her aksiyon paragrafi icin taslak uretir."""
    taslaklar: list[GorevTaslagi] = []
    for paragraf in _aksiyon_paragraflari(genelge_metni):
        oncelik, gerekce = oncelik_bul(paragraf)
        termin = tarih_bul(paragraf, bugun=bugun)
        if termin is None:
            termin = bugun + timedelta(days=VARSAYILAN_GUN)
            termin_gerekce = f"metinde tarih yok, {VARSAYILAN_GUN} gün varsayıldı"
        else:
            termin_gerekce = "termin metinden okundu"

        taslaklar.append(
            GorevTaslagi(
                baslik=_baslik(paragraf),
                aciklama=paragraf,
                oncelik=oncelik,
                onerilen_termin=termin,
                iller=il_bul(paragraf, tum_iller=tum_iller),
                kriterler=kriter_bul(paragraf),
                gerekce=f"{gerekce}; {termin_gerekce}",
            )
        )
    return taslaklar


def _aksiyon_paragraflari(metin: str) -> list[str]:
    """Baslik, imza ve selamlama satirlarini eler; yalnizca is tarif eden paragraflar kalir."""
    aday = [p.strip() for p in re.split(r"\n\s*\n|\n", metin) if len(p.strip()) > 25]
    return [p for p in aday if not _basliksal(p)]


def _basliksal(satir: str) -> bool:
    harfli = [k for k in satir if k.isalpha()]
    if len(harfli) >= 5 and satir == satir.upper():
        return True
    return bool(re.match(r"^(sayı|sayi|konu|tarih|ilgi)\s*[:.]", satir, re.IGNORECASE))


def _baslik(paragraf: str) -> str:
    ilk = re.split(r"(?<=[a-zçğıöşü])\.\s", paragraf)[0].strip()
    ilk = re.sub(r"\s+", " ", ilk)
    return ilk if len(ilk) <= 120 else ilk[:117].rsplit(" ", 1)[0] + "…"
