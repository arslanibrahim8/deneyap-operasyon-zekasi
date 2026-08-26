"""Risk motoru: kurallari kosar, puanlari toplar, gerekce cumlesini birlestirir.

Kara kutu skor kabul edilmez — her skorun yaninda okunabilir bir cumle doner.
"""

from __future__ import annotations

from dataclasses import dataclass

from app.domain.enums import Durum
from app.domain.risk.kurallar import KURALLAR, RiskGirdisi

# Skor yalnizca HENUZ GECIKMEMIS gorevler icindir (kabul kriteri 6.4).
SKORLANMAYAN_DURUMLAR = frozenset({Durum.GECIKTI, Durum.TAMAMLANDI})

AZAMI_SKOR = 100


@dataclass(frozen=True)
class RiskSonucu:
    skor: int
    gerekce_metni: str
    riskli_mi: bool


def _cumle_birlestir(parcalar: list[str]) -> str:
    if not parcalar:
        return "Bu görev için risk işareti bulunmadı."
    if len(parcalar) == 1:
        govde = parcalar[0]
    else:
        govde = ", ".join(parcalar[:-1]) + " ve " + parcalar[-1]
    return f"Bu görev riskli çünkü {govde}."


def skor_hesapla(girdi: RiskGirdisi, *, esik: int) -> RiskSonucu:
    """Kurallari kosar ve gerekceli skor dondurur.

    `esik` .env icindeki RISK_ESIGI degerinden gelir; koda gomulmez.
    """
    if girdi.durum in SKORLANMAYAN_DURUMLAR:
        return RiskSonucu(
            skor=0,
            gerekce_metni="Bu görev için risk skoru hesaplanmadı: görev zaten "
            f"'{girdi.durum.value}' durumunda.",
            riskli_mi=False,
        )

    toplam = 0
    gerekceler: list[str] = []
    for kural in KURALLAR:
        sonuc = kural(girdi)
        if sonuc.puan <= 0:
            continue
        if not sonuc.gerekce:
            raise ValueError(
                f"{kural.__name__} puan uretti ama gerekce vermedi. "
                "Gerekce uretmeyen kural motora kaydedilmez."
            )
        toplam += sonuc.puan
        gerekceler.append(sonuc.gerekce)

    skor = min(AZAMI_SKOR, toplam)
    return RiskSonucu(
        skor=skor,
        gerekce_metni=_cumle_birlestir(gerekceler),
        riskli_mi=skor >= esik,
    )
