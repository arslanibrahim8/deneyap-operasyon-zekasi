"""Model -> sema donusturucular. Route'lar bunu kullanir, kendisi donusturmez."""

from __future__ import annotations

from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import ayarlar
from app.models import Gorev, RiskSkoru
from app.schemas.gorev import GorevDetayi, GorevOzeti, KriterYaniti


def _risk_haritasi(oturum: Session, gorev_idler: list[int]) -> dict[int, RiskSkoru]:
    if not gorev_idler:
        return {}
    return {
        r.gorev_id: r
        for r in oturum.scalars(select(RiskSkoru).where(RiskSkoru.gorev_id.in_(gorev_idler)))
    }


def gorev_ozeti(gorev: Gorev, bugun: date, risk: RiskSkoru | None) -> GorevOzeti:
    fark = (gorev.termin - bugun).days
    a = ayarlar()
    return GorevOzeti(
        id=gorev.id,
        baslik=gorev.baslik,
        sorumlu_id=gorev.sorumlu_id,
        sorumlu_ad=gorev.sorumlu.ad,
        birim_id=gorev.birim_id,
        il=gorev.birim.il,
        baglam_id=gorev.baglam_id,
        oncelik=gorev.oncelik,
        termin=gorev.termin,
        durum=gorev.durum,
        kaynak=gorev.kaynak,
        gun_farki=fark,
        # T-3 / T-1 isaretlemesi (kriter 6.2)
        yaklasan_termin=gorev.durum in ("bekliyor", "devam_ediyor")
        and 0 <= fark <= max(a.yaklasan_termin_gunleri),
        riskli=bool(risk and risk.skor >= a.risk_esigi),
        risk_skoru=risk.skor if risk else None,
    )


def gorev_ozetleri(oturum: Session, gorevler: list[Gorev], bugun: date) -> list[GorevOzeti]:
    riskler = _risk_haritasi(oturum, [g.id for g in gorevler])
    return [gorev_ozeti(g, bugun, riskler.get(g.id)) for g in gorevler]


def gorev_detayi(oturum: Session, gorev: Gorev, bugun: date) -> GorevDetayi:
    risk = oturum.get(RiskSkoru, gorev.id)
    ozet = gorev_ozeti(gorev, bugun, risk)
    return GorevDetayi(
        **ozet.model_dump(),
        aciklama=gorev.aciklama,
        olusturma_zamani=gorev.olusturma_zamani,
        kriterler=[
            KriterYaniti(
                id=k.id,
                metin=k.metin,
                zorunlu=k.zorunlu,
                karsilandi=k.karsilandi,
                gerekce=k.gerekce,
            )
            for k in sorted(gorev.kriterler, key=lambda k: k.id)
        ],
    )
