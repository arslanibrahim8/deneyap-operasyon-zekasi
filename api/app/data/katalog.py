"""Kaynak katalogu — belge dosyalari ve surum/gecerlilik ustverisi.

sqlalchemy IMPORT ETMEZ. Olcum kosumu (tests/olcum/) bu modulu kullanir ve
veritabani olmadan calisir; kiyas testi boylece commit oncesi hook'a girebilecek
kadar hizli kalir.

Calisma zamani karsiligi app/services/kaynak_havuzu.py icindedir.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from pathlib import Path

from app.domain.asistan import Aday, bolumle
from app.domain.enums import BaglamTuru

KAYNAK_DIZINI = Path(__file__).resolve().parent / "kaynaklar"


@dataclass(frozen=True)
class KaynakTanimi:
    """Katalog satiri. Surum ve gecerlilik BURADAN gelir, dosya adindan degil."""

    dosya: str
    ad: str
    surum: str
    baglam: BaglamTuru
    gecerli_baslangic: date
    gecerli_bitis: date | None
    aktif: bool


# Ayni belgenin iki surumu kasten duruyor: v1 pasif, v2 yururlukte.
# Celiski tespiti ancak boyle gosterilebilir — tek surumlu bir havuzda
# "surum celiskisi" iddiasi kanitlanamaz.
KAYNAK_KATALOGU: tuple[KaynakTanimi, ...] = (
    KaynakTanimi(
        dosya="deneyap_egitmen_yonergesi_v1.txt",
        ad="DENEYAP Eğitmen Yönergesi",
        surum="1.0",
        baglam=BaglamTuru.PROGRAM,
        gecerli_baslangic=date(2024, 9, 1),
        gecerli_bitis=date(2025, 8, 31),
        aktif=False,
    ),
    KaynakTanimi(
        dosya="deneyap_egitmen_yonergesi_v2.txt",
        ad="DENEYAP Eğitmen Yönergesi",
        surum="2.0",
        baglam=BaglamTuru.PROGRAM,
        gecerli_baslangic=date(2025, 9, 1),
        gecerli_bitis=None,
        aktif=True,
    ),
    KaynakTanimi(
        dosya="il_sorumlusu_operasyon_kilavuzu_v1.txt",
        ad="İl Sorumlusu Operasyon Kılavuzu",
        surum="1.0",
        baglam=BaglamTuru.PROGRAM,
        gecerli_baslangic=date(2025, 9, 1),
        gecerli_bitis=None,
        aktif=True,
    ),
    KaynakTanimi(
        dosya="teknofest_yarisma_sartnamesi.txt",
        ad="TEKNOFEST Yarışma Şartnamesi",
        surum="1.0",
        baglam=BaglamTuru.YARISMA,
        gecerli_baslangic=date(2025, 10, 1),
        gecerli_bitis=None,
        aktif=True,
    ),
)


def dosyadan_adaylar(*, yalnizca_aktif: bool = True) -> list[Aday]:
    """Katalogdaki belgeleri okuyup bolumler. Veritabani gerektirmez."""
    adaylar: list[Aday] = []
    parca_id = 0
    for belge_id, tanim in enumerate(KAYNAK_KATALOGU, start=1):
        if yalnizca_aktif and not tanim.aktif:
            continue
        yol = KAYNAK_DIZINI / tanim.dosya
        if not yol.exists():  # pragma: no cover — katalog ile dosya uyusmuyorsa
            continue
        for parca in bolumle(yol.read_text(encoding="utf-8")):
            parca_id += 1
            adaylar.append(
                Aday(
                    parca_id=parca_id,
                    belge_id=belge_id,
                    belge_adi=tanim.ad,
                    surum=tanim.surum,
                    baslik=parca.baslik,
                    madde_no=parca.madde_no,
                    sayfa=parca.sayfa,
                    metin=parca.metin,
                )
            )
    return adaylar


