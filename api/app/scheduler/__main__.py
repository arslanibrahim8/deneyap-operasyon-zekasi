"""Zamanlanmis is calistiricisi — madde 6.

  docker compose:  python -m app.scheduler              (surekli)
  make tarama:     python -m app.scheduler --bir-kez    (demo icin elle tetikleme)

Su an kayitli is yok. K1 termin taramasini yazdiginda TEK EKLEME NOKTASI
asagidaki tarama_calistir() fonksiyonudur — docker-compose ve Makefile
degistirilmez.
"""

from __future__ import annotations

import argparse
import logging
import os
import time

logging.basicConfig(level=logging.INFO, format="%(asctime)s scheduler %(levelname)s %(message)s")
gunluk = logging.getLogger(__name__)


def tarama_calistir() -> None:
    """Termin taramasi. Su an bos — K1 buraya yazacak.

    Sirasiyla yapilacaklar (.claude/skills/madde-dogrulama/kabul-kriterleri.md):
      6.1  termini gecen bekliyor/devam_ediyor gorevleri Gecikti'ye dusur
           (bu gecisi YALNIZCA burasi yapabilir; kullanici istegiyle yazilamaz)
      6.2  YAKLASAN_TERMIN_GUNLERI degerine gore T-3 / T-1 isaretle
      6.3  ilgili sorumluya uygulama ici bildirim uret
      6.4  risk skorlarini yeniden hesapla; her skor bir gerekce cumlesiyle
    """
    gunluk.info("tarama calisti — kayitli is yok (K1 tarama_calistir() icini dolduracak)")


def main() -> None:
    ayristirici = argparse.ArgumentParser(prog="app.scheduler", description="Termin taramasi")
    ayristirici.add_argument(
        "--bir-kez", action="store_true", help="Tek sefer calis ve cik (demo icin)"
    )
    argumanlar = ayristirici.parse_args()

    if argumanlar.bir_kez:
        tarama_calistir()
        return

    siklik_dakika = int(os.getenv("TARAMA_SIKLIGI_DAKIKA", "15"))
    gunluk.info("zamanlanmis is basladi — her %s dakikada bir", siklik_dakika)
    while True:
        try:
            tarama_calistir()
        except Exception:  # noqa: BLE001 — tek bir tarama hatasi servisi dusurmesin
            gunluk.exception("tarama hata verdi, sonraki turda tekrar denenecek")
        time.sleep(siklik_dakika * 60)


if __name__ == "__main__":
    main()
