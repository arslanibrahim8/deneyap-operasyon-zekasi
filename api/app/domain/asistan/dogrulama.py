"""Model ciktisinin kaynaga dayandigini MEKANIK olarak dogrular.

Bu modul sqlalchemy, fastapi ve model istemcisi import etmez.

NEDEN VAR: bir dil modeline "yalnizca verilen metinden cevapla" demek bir
niyet beyanidir, guvence degil. Guvence, ciktinin kaynakla karsilastirilmasidir.

Iki kontrol yapilir ve ikisi de gecmeden model ciktisi KULLANILMAZ:

  1 SAYI KONTROLU  — yanittaki her sayi kaynakta da gecmeli. Bu alanda en
    tehlikeli hata uydurulmus sayidir: "48 saat" yerine "72 saat" diyen bir
    asistan, il sorumlusuna kural ihlali yaptirir. Tek bir kacak sayi ciktiyi
    tumden reddettirir.
  2 DAYANAK ORANI  — yanittaki icerik terimlerinin cogu kaynakta gecmeli.
    Model kendi bilgisinden cumle eklediyse bu oran duser.

Kontrol dusunce model ciktisi atilir ve kaynak parcanin KENDI cumlesi doner.
Boylece model yalnizca IYILESTIREBILIR, bozamaz.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from app.domain.asistan.metin import terimler

_SAYI = re.compile(r"\d+(?:[.,]\d+)?")

# Yanit terimlerinin en az bu kadari kaynakta gecmeli.
VARSAYILAN_DAYANAK_ESIGI = 0.75


@dataclass(frozen=True)
class DayanakSonucu:
    gecti: bool
    oran: float
    kacak_sayilar: tuple[str, ...]
    kacak_terimler: tuple[str, ...]

    @property
    def sebep(self) -> str:
        if self.kacak_sayilar:
            return f"kaynakta geçmeyen sayı üretildi: {', '.join(self.kacak_sayilar)}"
        if not self.gecti:
            return f"yanıtın yalnızca %{self.oran * 100:.0f}'i kaynağa dayanıyor"
        return "yanıt kaynağa dayanıyor"


def _sayilar(metin: str) -> set[str]:
    return {s.replace(",", ".").rstrip("0").rstrip(".") or "0" for s in _SAYI.findall(metin)}


def dayanak_kontrol(
    yanit: str, kaynak: str, *, esik: float = VARSAYILAN_DAYANAK_ESIGI
) -> DayanakSonucu:
    """Model ciktisini kaynak parcayla karsilastirir."""
    kacak_sayilar = tuple(sorted(_sayilar(yanit) - _sayilar(kaynak)))

    yanit_terimleri = list(dict.fromkeys(terimler(yanit)))
    kaynak_terimleri = set(terimler(kaynak))
    if not yanit_terimleri:
        return DayanakSonucu(False, 0.0, kacak_sayilar, ())

    kacak_terimler = tuple(t for t in yanit_terimleri if t not in kaynak_terimleri)
    oran = 1 - len(kacak_terimler) / len(yanit_terimleri)

    return DayanakSonucu(
        gecti=not kacak_sayilar and oran >= esik,
        oran=round(oran, 2),
        kacak_sayilar=kacak_sayilar,
        kacak_terimler=kacak_terimler[:8],
    )
