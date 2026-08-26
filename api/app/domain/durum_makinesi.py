"""Gorev durum makinesi — TDD zorunlu alan (a).

Gorev durumu YALNIZCA buradan gecerek degisir. Baska bir yazma yolu acilmaz.
Bu modul sqlalchemy ve fastapi import etmez.

Kabul kriterleri: 5.1, 5.2, 5.3, 5.4 ve 6.1'in "kullanici isaretlemesiyle degil" kismi.
"""

from __future__ import annotations

from dataclasses import dataclass

from app.domain.enums import Durum

# Listelenmeyen her gecis reddedilir. bekliyor -> tamamlandi YOKTUR.
GECERLI_GECISLER: dict[Durum, frozenset[Durum]] = {
    Durum.BEKLIYOR: frozenset({Durum.DEVAM_EDIYOR, Durum.GECIKTI}),
    Durum.DEVAM_EDIYOR: frozenset({Durum.TAMAMLANDI, Durum.GECIKTI}),
    Durum.GECIKTI: frozenset({Durum.DEVAM_EDIYOR, Durum.TAMAMLANDI}),
    Durum.TAMAMLANDI: frozenset(),  # terminal
}

# Yalnizca zamanlanmis is yazabilir (kriter 6.1).
SISTEM_GECISLERI: frozenset[Durum] = frozenset({Durum.GECIKTI})

# Aciklama zorunlu (kriter 5.3).
ACIKLAMA_GEREKEN: frozenset[Durum] = frozenset({Durum.DEVAM_EDIYOR, Durum.TAMAMLANDI})

# Kapanis kalite kapisi (kriter 5.4).
KRITER_GEREKEN: frozenset[Durum] = frozenset({Durum.TAMAMLANDI})


class GecisHatasi(Exception):
    """Gecersiz durum gecisi. `kod` API sozlesmesindeki hata koduna karsilik gelir."""

    def __init__(self, kod: str, mesaj: str, http_kodu: int) -> None:
        super().__init__(mesaj)
        self.kod = kod
        self.mesaj = mesaj
        self.http_kodu = http_kodu


@dataclass(frozen=True)
class GecisIstegi:
    mevcut: Durum
    yeni: Durum
    aciklama: str | None
    zorunlu_kriterler_karsilandi: bool
    aktor_sistem_mi: bool = False


def gecis_dogrula(istek: GecisIstegi) -> None:
    """Gecisi dogrular. Gecersizse GecisHatasi firlatir, gecerliyse sessizce doner.

    Kontrol sirasi kasten sabittir: once gecisin kendisi, sonra aciklama, sonra kriter.
    Boylece kullaniciya once en temel sorun bildirilir.
    """
    if istek.yeni not in GECERLI_GECISLER[istek.mevcut]:
        raise GecisHatasi(
            "gecersiz_gecis",
            f"'{istek.mevcut}' durumundan '{istek.yeni}' durumuna geçilemez.",
            409,
        )

    if istek.yeni in SISTEM_GECISLERI and not istek.aktor_sistem_mi:
        raise GecisHatasi(
            "gecersiz_gecis",
            f"'{istek.yeni}' durumu yalnızca zamanlanmış iş tarafından yazılır.",
            409,
        )

    if (
        not istek.aktor_sistem_mi
        and istek.yeni in ACIKLAMA_GEREKEN
        and not (istek.aciklama or "").strip()
    ):
        raise GecisHatasi(
            "dogrulama_hatasi",
            f"'{istek.yeni}' durumuna geçerken açıklama zorunludur.",
            422,
        )

    if istek.yeni in KRITER_GEREKEN and not istek.zorunlu_kriterler_karsilandi:
        raise GecisHatasi(
            "kriter_karsilanmadi",
            "Zorunlu kabul kriterleri işaretlenmeden görev tamamlanamaz.",
            409,
        )
