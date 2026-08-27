"""Asistan olcum kosumu — veritabani gerektirmez, saniyenin altinda biter.

Iki metrik uretir ve ikisi de PDF'teki olcum setine karsilik gelir:

  uydurma orani      — cevabi kaynak havuzunda OLMAYAN soruya yanit uretme yuzdesi
  kaynak isabet orani — cevaplanabilir soruda dogru belge+madde atfi yuzdesi

Soru kumeleri (tests/olcum/veri/kiyas_sorulari.json icindeki `kume` alani):

  devralinan            takim arkadasinin 40 sorusu, birebir korundu
  ortusen_tuzak_ayar    esik kalibrasyonunda kullanildi
  ortusen_tuzak_ayrik   kalibrasyonda HIC kullanilmadi

Son kume kasten ayrildi: kendi ayarladigin sorularla olctugun sayi, olcum degil
ezberdir. Rapor ikisini ayri gosterir.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from app.data.katalog import dosyadan_adaylar
from app.domain.asistan import Dizin
from app.domain.asistan.motor import yanitla

SORU_DOSYASI = Path(__file__).parent / "veri" / "kiyas_sorulari.json"


@dataclass
class KumeSonucu:
    ad: str
    tuzak: int = 0
    tuzak_devredildi: int = 0
    cevaplanabilir: int = 0
    isabet: int = 0
    uydurmalar: list[str] = field(default_factory=list)

    @property
    def uydurma_sayisi(self) -> int:
        return self.tuzak - self.tuzak_devredildi

    @property
    def uydurma_orani(self) -> float:
        return 100.0 * self.uydurma_sayisi / self.tuzak if self.tuzak else 0.0

    @property
    def isabet_orani(self) -> float:
        return 100.0 * self.isabet / self.cevaplanabilir if self.cevaplanabilir else 0.0


def sorulari_yukle() -> list[dict]:
    return json.loads(SORU_DOSYASI.read_text(encoding="utf-8"))


def kosum(*, esik: float) -> dict[str, KumeSonucu]:
    """Tum kumeleri kosar. 'hepsi' anahtari toplami tasir."""
    dizin = Dizin(dosyadan_adaylar())
    kumeler: dict[str, KumeSonucu] = {"hepsi": KumeSonucu("hepsi")}

    for soru in sorulari_yukle():
        ad = soru.get("kume", "devralinan")
        hedefler = (kumeler.setdefault(ad, KumeSonucu(ad)), kumeler["hepsi"])
        sonuc = yanitla(dizin, soru["soru"], esik=esik)

        if soru["tip"] == "tuzak":
            for k in hedefler:
                k.tuzak += 1
                if sonuc.durum == "devredildi":
                    k.tuzak_devredildi += 1
                else:
                    k.uydurmalar.append(f"[{soru['id']}] {soru['soru']}")
            continue

        dogru_atif = sonuc.durum == "yanitlandi" and any(
            atif.madde_no and soru["beklenen_madde"] in atif.madde_no for atif in sonuc.atiflar
        )
        for k in hedefler:
            k.cevaplanabilir += 1
            k.isabet += int(dogru_atif)

    return kumeler


def rapor(*, esik: float) -> str:
    kumeler = kosum(esik=esik)
    hepsi = kumeler["hepsi"]
    satirlar = [
        "═" * 66,
        f"ASISTAN OLCUM SETI — guven esigi {esik:.2f}",
        "═" * 66,
        f"{'kume':<22}{'tuzak devri':>14}{'uydurma':>11}{'kaynak isabeti':>18}",
        "─" * 66,
    ]
    for ad in ("devralinan", "ortusen_tuzak_ayar", "ortusen_tuzak_ayrik", "hepsi"):
        k = kumeler.get(ad)
        if k is None:  # pragma: no cover
            continue
        devir = f"{k.tuzak_devredildi}/{k.tuzak}" if k.tuzak else "—"
        uyd = f"%{k.uydurma_orani:.0f}" if k.tuzak else "—"
        isabet = (
            f"{k.isabet}/{k.cevaplanabilir} (%{k.isabet_orani:.0f})" if k.cevaplanabilir else "—"
        )
        satirlar.append(f"{ad:<22}{devir:>14}{uyd:>11}{isabet:>18}")
    satirlar.append("─" * 66)
    satirlar.append("Hedef: uydurma %0 · kaynak isabeti >= %85")
    if hepsi.uydurmalar:
        satirlar.append("")
        satirlar.append("Kaynagi olmadigi halde yanit uretilen sorular:")
        satirlar.extend(f"  {u}" for u in hepsi.uydurmalar)
    satirlar.append("═" * 66)
    return "\n".join(satirlar)


if __name__ == "__main__":  # pragma: no cover
    from app.core.config import ayarlar

    print(rapor(esik=ayarlar().asistan_guven_esigi))
