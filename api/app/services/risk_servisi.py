"""Risk servisi — domain kurallarina girdi toplar ve sonucu saklar.

Kural motoru saf ve DB'siz (app/domain/risk/). Burasi yalnizca veriyi toplar,
esigi .env'den okur ve sonucu risk_skoru tablosuna yazar.
"""

from __future__ import annotations

from datetime import date, timedelta

from sqlalchemy import Date, cast, delete, func, select
from sqlalchemy.orm import Session

from app.core.config import ayarlar
from app.core.maskeleme import maskele
from app.domain.enums import Durum, OlayTipi, Oncelik, RiskKarari
from app.domain.risk.kurallar import RiskGirdisi
from app.domain.risk.motor import RiskSonucu, skor_hesapla
from app.domain.yetki import Kimlik
from app.models import Gorev, GorevOlayi, RiskSkoru


def _birim_gecmisi(oturum: Session, birim_id: int, bugun: date) -> tuple[float, int]:
    """(gecikme orani, degerlendirilen gorev sayisi).

    'Gec tamamlandi' = tamamlandi olayinin zamani termini gecmis.
    """
    baslangic = bugun - timedelta(days=ayarlar().risk_gecmis_pencere_gun)
    satir = oturum.execute(
        select(
            func.count().filter(cast(GorevOlayi.zaman, Date) > Gorev.termin),
            func.count(),
        )
        .select_from(Gorev)
        .join(GorevOlayi, GorevOlayi.gorev_id == Gorev.id)
        .where(
            Gorev.birim_id == birim_id,
            GorevOlayi.yeni_durum == Durum.TAMAMLANDI.value,
            cast(GorevOlayi.zaman, Date) >= baslangic,
        )
    ).one()
    gec, toplam = int(satir[0] or 0), int(satir[1] or 0)
    return (gec / toplam if toplam else 0.0), toplam


def _sorumlu_yuku(oturum: Session, sorumlu_id: int) -> int:
    return int(
        oturum.scalar(
            select(func.count())
            .select_from(Gorev)
            .where(
                Gorev.sorumlu_id == sorumlu_id,
                Gorev.durum.in_([Durum.BEKLIYOR.value, Durum.DEVAM_EDIYOR.value]),
            )
        )
        or 0
    )


def girdi_topla(oturum: Session, gorev: Gorev, bugun: date) -> RiskGirdisi:
    oran, sayi = _birim_gecmisi(oturum, gorev.birim_id, bugun)
    return RiskGirdisi(
        durum=Durum(gorev.durum),
        termin=gorev.termin,
        oncelik=Oncelik(gorev.oncelik),
        simdi=bugun,
        birim_gecmis_gecikme_orani=oran,
        birim_gecmis_gorev_sayisi=sayi,
        sorumlu_acik_gorev_sayisi=_sorumlu_yuku(oturum, gorev.sorumlu_id),
    )


def gorev_riski(oturum: Session, gorev: Gorev, bugun: date) -> RiskSonucu:
    return skor_hesapla(girdi_topla(oturum, gorev, bugun), esik=ayarlar().risk_esigi)


def riski_kaydet(oturum: Session, gorev: Gorev, bugun: date) -> RiskSonucu:
    """Skoru hesaplar ve risk_skoru tablosuna yazar (gorev basina tek satir)."""
    sonuc = gorev_riski(oturum, gorev, bugun)
    kayit = oturum.get(RiskSkoru, gorev.id)
    if kayit is None:
        kayit = RiskSkoru(gorev_id=gorev.id)
        oturum.add(kayit)
    kayit.skor = sonuc.skor
    kayit.gerekce_metni = sonuc.gerekce_metni  # gerekce ZORUNLU; motor bos birakmaz
    kayit.hesap_zamani = func.now()
    return sonuc


ACIK_DURUMLAR = (Durum.BEKLIYOR.value, Durum.DEVAM_EDIYOR.value)


def bayat_skorlari_temizle(oturum: Session) -> int:
    """Acik olmayan gorevlerin risk skoru satirini siler.

    Gorev Gecikti'ye dustugunde eski skor satiri ortada kalirsa riskli=true
    filtresine sizar ve kriter 6.4 duser: "HENUZ GECIKMEMIS ama riskli gorevler".
    Gecikmis gorev zaten gecikti; tahmine ihtiyaci yok.
    """
    bayatlar = list(
        oturum.scalars(
            select(RiskSkoru.gorev_id)
            .join(Gorev, Gorev.id == RiskSkoru.gorev_id)
            .where(Gorev.durum.notin_(ACIK_DURUMLAR))
        )
    )
    if bayatlar:
        oturum.execute(delete(RiskSkoru).where(RiskSkoru.gorev_id.in_(bayatlar)))
    return len(bayatlar)


def tum_riskleri_yenile(oturum: Session, bugun: date) -> int:
    """Zamanlanmis is icin. Yalnizca acik gorevleri skorlar."""
    bayat_skorlari_temizle(oturum)
    gorevler = list(oturum.scalars(select(Gorev).where(Gorev.durum.in_(ACIK_DURUMLAR))).unique())
    for gorev in gorevler:
        riski_kaydet(oturum, gorev, bugun)
    oturum.commit()
    return len(gorevler)


def risk_karari_kaydet(
    oturum: Session,
    kimlik: Kimlik,
    gorev: Gorev,
    karar: RiskKarari,
    gerekce: str,
) -> GorevOlayi:
    """Koordinatorun skora verdigi karari denetim izine yazar.

    Skor bir ONERIDIR; bu fonksiyon onerinin ne yapildigini kaydeder. Model
    onerisiyle insan karari boylece ayirt edilebilir: aktor_id dolu oldugu icin
    satir "Sistem" degil, karari veren kisidir.

    gorev.durum'a DOKUNMAZ. Durum yalnizca durum makinesinden gecer.
    """
    skor = oturum.get(RiskSkoru, gorev.id)
    olay = GorevOlayi(
        gorev_id=gorev.id,
        tip=OlayTipi.RISK_KARARI.value,
        aciklama=(
            f"Risk skoru {skor.skor if skor else 0} önerisi için karar: "
            f"{karar.value}. Gerekçe: {maskele(gerekce)}"
        ),
        aktor_id=kimlik.kullanici_id,
    )
    oturum.add(olay)
    oturum.commit()
    return olay
