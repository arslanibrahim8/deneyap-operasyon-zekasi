"""Zamanlanmis is calistiricisi — madde 6.

  docker compose:  python -m app.scheduler              (surekli)
  make tarama:     python -m app.scheduler --bir-kez    (demo icin elle tetikleme)
"""

from __future__ import annotations

import argparse
import logging
import time

from app.core.config import ayarlar
from app.core.veritabani import OturumUret
from app.services.tarama_servisi import tarama_calistir

logging.basicConfig(level=logging.INFO, format="%(asctime)s scheduler %(levelname)s %(message)s")
gunluk = logging.getLogger(__name__)


def bir_tur() -> None:
    with OturumUret() as oturum:
        sonuc = tarama_calistir(oturum)
    gunluk.info("tarama bitti — %s", sonuc.ozet())
    for satir in sonuc.ayrintilar[:10]:
        gunluk.info("  %s", satir)


def main() -> None:
    ayristirici = argparse.ArgumentParser(prog="app.scheduler", description="Termin taramasi")
    ayristirici.add_argument(
        "--bir-kez", action="store_true", help="Tek sefer calis ve cik (demo icin)"
    )
    argumanlar = ayristirici.parse_args()

    if argumanlar.bir_kez:
        bir_tur()
        return

    siklik_dakika = ayarlar().tarama_sikligi_dakika
    gunluk.info("zamanlanmis is basladi — her %s dakikada bir", siklik_dakika)
    while True:
        try:
            bir_tur()
        except Exception:  # noqa: BLE001 — tek bir tarama hatasi servisi dusurmesin
            gunluk.exception("tarama hata verdi, sonraki turda tekrar denenecek")
        time.sleep(siklik_dakika * 60)


if __name__ == "__main__":
    main()
