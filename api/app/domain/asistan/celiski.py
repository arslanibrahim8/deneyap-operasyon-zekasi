"""Surum ve kural celiskisi tespiti — V1.

Bu modul sqlalchemy ve fastapi import etmez.

Iki farkli belge (veya ayni belgenin iki surumu) AYNI konuyu FARKLI sayiyla
duzenliyorsa uyari uretilir. "Devamsizlik siniri %25" ile "devamsizlik siniri
%20" ayni cumlenin iki surumudur; hangisinin gecerli oldugunu soyleyemeyen bir
asistan il sorumlusunu yanlis yonlendirir.

Konu esligi anahtar kelime ORTUSMESINDEN turetilir, baslik esitliginden degil:
iki belgenin bolum baslıklari nadiren birebir aynidir.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from app.domain.asistan.getirme import Aday
from app.domain.asistan.metin import kucult, terimler

# "%20", "48 saat", "3 iş günü", "10 gün", "25 MB"
_YUZDE = re.compile(r"%\s*(\d+)")
_OLCULU = re.compile(
    r"(\d+)\s*(iş günü|is gunu|saat|gün|gun|hafta|ay|kişi|kisi|mb|dakika)", re.IGNORECASE
)

# Ayni buyuklugun iki yazimi celiski sayilmaz: 48 saat = 2 gun.
_SAATE_CEVIR = {"saat": 1, "gün": 24, "gun": 24, "iş günü": 24, "is gunu": 24, "hafta": 168}

_ORTUSME_ESIGI = 0.30


@dataclass(frozen=True)
class Olcu:
    """Metinden cikarilan sayisal kural."""

    birim: str
    deger: int

    @property
    def karsilastirilabilir(self) -> float:
        """Zaman birimleri saate cevrilir; digerleri oldugu gibi kalir."""
        return self.deger * _SAATE_CEVIR.get(self.birim, 1)


@dataclass(frozen=True)
class Celiski:
    konu: str
    birim: str
    kaynak_a: str
    deger_a: int
    kaynak_b: str
    deger_b: int

    @property
    def uyari(self) -> str:
        return (
            f"{self.konu} konusunda iki kaynak farklı değer veriyor: "
            f"{self.kaynak_a} → {self.deger_a} {self.birim}, "
            f"{self.kaynak_b} → {self.deger_b} {self.birim}. "
            f"Geçerlilik tarihi güncel olan esas alınmalıdır."
        )


def olculeri_cikar(metin: str) -> list[Olcu]:
    """Metindeki sayisal kurallari normalize eder."""
    cikti = [Olcu(birim="%", deger=int(d)) for d in _YUZDE.findall(metin)]
    for deger, birim in _OLCULU.findall(metin):
        cikti.append(Olcu(birim=kucult(birim), deger=int(deger)))
    return cikti


def _konu_ortusmesi(a: Aday, b: Aday) -> tuple[float, frozenset[str]]:
    ta, tb = frozenset(terimler(a.metin)), frozenset(terimler(b.metin))
    if not ta or not tb:
        return 0.0, frozenset()
    ortak = ta & tb
    return len(ortak) / len(ta | tb), ortak


def celiskileri_bul(adaylar: list[Aday]) -> list[Celiski]:
    """Farkli belgeler arasindaki sayisal kural celiskilerini listeler.

    Ayni belgenin ayni surumu icindeki iki parca karsilastirilmaz — bir yonergenin
    kendi icinde farkli maddelerde farkli sureler olmasi celiski degil, kapsam farkidir.
    """
    celiskiler: list[Celiski] = []
    for i, a in enumerate(adaylar):
        for b in adaylar[i + 1 :]:
            if (a.belge_adi, a.surum) == (b.belge_adi, b.surum):
                continue

            ortusme, ortak = _konu_ortusmesi(a, b)
            if ortusme < _ORTUSME_ESIGI:
                continue

            for oa in olculeri_cikar(a.metin):
                for ob in olculeri_cikar(b.metin):
                    ayni_tur = oa.birim == ob.birim or (
                        oa.birim in _SAATE_CEVIR and ob.birim in _SAATE_CEVIR
                    )
                    if not ayni_tur:
                        continue
                    if oa.karsilastirilabilir == ob.karsilastirilabilir:
                        continue
                    celiskiler.append(
                        Celiski(
                            konu=_konu_etiketi(ortak, a),
                            birim=oa.birim,
                            kaynak_a=f"{a.belge_adi} v{a.surum} · {a.madde_no or a.baslik}",
                            deger_a=oa.deger,
                            kaynak_b=f"{b.belge_adi} v{b.surum} · {b.madde_no or b.baslik}",
                            deger_b=ob.deger,
                        )
                    )
    return celiskiler


# "ve", "ile" gibi baglaclar madde basliginin ortasinda kucuk harfle durur ve
# basligi bolmemelidir: "Malzeme ve Kit Sayimi".
_BAGLAC = frozenset({"ve", "ile", "veya", "ya", "da", "de"})


def _konu_etiketi(ortak: frozenset[str], aday: Aday) -> str:
    """Insan okuyacagi konu adi — madde BASLIGI, madde govdesi degil.

    Bolumleme baslik satiriyla govdeyi tek metne birlestiriyor:
        "Madde 5: Malzeme ve Kit Sayimi Her egitim modulu bitiminde ..."
    Iki nokta sonrasini ilk noktaya kadar almak butun bir cumleyi konu adi
    yapiyordu. Baslik Title Case yazildigi icin buyuk harfle baslayan kelime
    dizisini aliyoruz; govdenin ilk kelimesi de cumle basi oldugu icin buyuk
    harfli olur, onu da atiyoruz (ardindan kucuk harfli kelime geliyorsa).
    """
    if aday.madde_no and ":" in aday.metin:
        govde = aday.metin.split(":", 1)[1].strip()
        kelimeler = govde.split()
        alinan: list[str] = []
        for k in kelimeler:
            if k[:1].isupper() or k.lower() in _BAGLAC:
                alinan.append(k)
            else:
                break
        # Son buyuk harfli kelimenin ardindan kucuk harfli kelime geliyorsa
        # o kelime baslik degil, govdenin ilk cumlesinin basidir.
        if alinan and len(alinan) < len(kelimeler) and alinan[-1].lower() not in _BAGLAC:
            alinan.pop()
        if alinan:
            return " ".join(alinan)[:60]
    return aday.baslik[:60] if aday.baslik else ", ".join(sorted(ortak)[:3])
