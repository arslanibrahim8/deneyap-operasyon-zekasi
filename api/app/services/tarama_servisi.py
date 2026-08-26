"""Termin taramasi — madde 6.

  6.1 termini gecen gorevler OTOMATIK Gecikti'ye duser (kullanici isaretlemesiyle degil)
  6.2 yaklasan termin (T-3, T-1) isaretlenir
  6.3 ilgili sorumluya uygulama ici bildirim duser
  6.4 risk skorlari yeniden hesaplanir

Gecikti gecisini YALNIZCA burasi yapabilir: durum makinesine aktor_sistem_mi=True
ile gidilir. Kullanici istegiyle gecikti yazilamaz (bkz. test_durum_makinesi.py).
Olay kaydinda aktor_id NULL kalir — yani "Sistem".
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import ayarlar
from app.domain.durum_makinesi import GecisIstegi, gecis_dogrula
from app.domain.enums import Durum, OlayTipi
from app.models import Gorev, GorevOlayi
from app.services.bildirim_servisi import bildirim_uret
from app.services.risk_servisi import bayat_skorlari_temizle, riski_kaydet

ACIK_DURUMLAR = (Durum.BEKLIYOR.value, Durum.DEVAM_EDIYOR.value)


@dataclass
class TaramaSonucu:
    gecikti_isaretlenen: int = 0
    yaklasan_bildirim: int = 0
    gecikme_bildirimi: int = 0
    risk_hesaplanan: int = 0
    bayat_skor_silinen: int = 0
    riskli_gorev: int = 0
    ayrintilar: list[str] = field(default_factory=list)

    def ozet(self) -> str:
        return (
            f"gecikti={self.gecikti_isaretlenen} "
            f"yaklasan_bildirim={self.yaklasan_bildirim} "
            f"gecikme_bildirimi={self.gecikme_bildirimi} "
            f"risk_hesaplanan={self.risk_hesaplanan} riskli={self.riskli_gorev} "
            f"bayat_skor_silinen={self.bayat_skor_silinen}"
        )


def tarama_calistir(oturum: Session, bugun: date | None = None) -> TaramaSonucu:
    a = ayarlar()
    bugun = bugun or date.today()
    sonuc = TaramaSonucu()

    acik_gorevler = list(
        oturum.scalars(select(Gorev).where(Gorev.durum.in_(ACIK_DURUMLAR))).unique()
    )

    for gorev in acik_gorevler:
        kalan = (gorev.termin - bugun).days

        # ── 6.1 · Termini gecen gorev otomatik Gecikti ────────────────────
        if kalan < 0:
            gecis_dogrula(
                GecisIstegi(
                    mevcut=Durum(gorev.durum),
                    yeni=Durum.GECIKTI,
                    aciklama=None,
                    zorunlu_kriterler_karsilandi=True,
                    aktor_sistem_mi=True,  # bu gecisi yalnizca sistem yapabilir
                )
            )
            eski = gorev.durum
            gorev.durum = Durum.GECIKTI.value
            oturum.add(
                GorevOlayi(
                    gorev_id=gorev.id,
                    tip=OlayTipi.DURUM_DEGISIKLIGI.value,
                    eski_durum=eski,
                    yeni_durum=Durum.GECIKTI.value,
                    aciklama=f"Termin {abs(kalan)} gün önce geçti; otomatik olarak "
                    f"Gecikti'ye alındı.",
                    aktor_id=None,  # NULL = Sistem
                )
            )
            sonuc.gecikti_isaretlenen += 1
            sonuc.ayrintilar.append(f"gecikti: gorev {gorev.id} ({gorev.birim.il})")

            # ── 6.3 · Bildirim ────────────────────────────────────────────
            if bildirim_uret(
                oturum,
                kullanici_id=gorev.sorumlu_id,
                gorev_id=gorev.id,
                tip="gecikti",
                metin=f"Termin geçti: {gorev.baslik}",
            ):
                sonuc.gecikme_bildirimi += 1

        # ── 6.2 · Yaklasan termin (T-3, T-1) ─────────────────────────────
        elif kalan in a.yaklasan_termin_gunleri:
            if bildirim_uret(
                oturum,
                kullanici_id=gorev.sorumlu_id,
                gorev_id=gorev.id,
                tip=f"yaklasan_termin_t{kalan}",
                metin=f"Termine {kalan} gün kaldı: {gorev.baslik}",
            ):
                sonuc.yaklasan_bildirim += 1

    oturum.commit()

    # ── 6.4 · Risk skorlari ──────────────────────────────────────────────
    # Gecikti'ye dusenlerin eski skor satiri once silinir; yoksa riskli
    # listesine sizar ve "henuz gecikmemis ama riskli" iddiasi coker.
    sonuc.bayat_skor_silinen = bayat_skorlari_temizle(oturum)
    for gorev in oturum.scalars(select(Gorev).where(Gorev.durum.in_(ACIK_DURUMLAR))).unique():
        risk = riski_kaydet(oturum, gorev, bugun)
        sonuc.risk_hesaplanan += 1
        if risk.riskli_mi:
            sonuc.riskli_gorev += 1
    oturum.commit()

    return sonuc
