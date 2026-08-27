"""Genelge servisi — taslak uretimi ve toplu kalicilastirma.

Iki adim KASTEN ayri. `taslak_uret` hicbir sey yazmaz; `toplu_olustur` yalnizca
insanin duzeltip onayladigini yazar. Model gorev "olusturmaz", oneri yapar.
"""

from __future__ import annotations

from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.enums import Kaynak
from app.domain.genelge import taslak_uret
from app.domain.yetki import Kimlik
from app.models import Baglam, Birim, Gorev
from app.schemas.gorev import (
    GorevOlusturma,
    GorevTaslagi,
    KriterGirdisi,
    TaslakYaniti,
    TopluGorevIstegi,
)
from app.services.gorev_servisi import BulunamadiHatasi, gorev_olustur


def _il_adlari(oturum: Session) -> tuple[str, ...]:
    return tuple(oturum.scalars(select(Birim.il).where(Birim.tur == "il").order_by(Birim.il)))


def taslaklari_uret(oturum: Session, metin: str, *, bugun: date) -> TaslakYaniti:
    """Metinden taslak listesi. Veritabanina HICBIR SEY yazilmaz."""
    taslaklar = taslak_uret(metin, bugun=bugun, tum_iller=_il_adlari(oturum))
    return TaslakYaniti(
        taslaklar=[
            GorevTaslagi(
                baslik=t.baslik,
                aciklama=t.aciklama,
                iller=list(t.iller),
                oncelik=t.oncelik,
                onerilen_termin=t.onerilen_termin,
                kriterler=[KriterGirdisi(metin=k.metin, zorunlu=k.zorunlu) for k in t.kriterler],
                gerekce=t.gerekce,
            )
            for t in taslaklar
        ]
    )


def toplu_olustur(oturum: Session, kimlik: Kimlik, istek: TopluGorevIstegi) -> list[Gorev]:
    """Onaylanmis taslaklari gorev satirlarina cevirir.

    `kaynak='genelge'` isaretlenir: hangi gorevlerin genelgeden dogdugu denetim
    izinde ayirt edilebilsin.
    """
    # Once kontrol: gecersiz baglam_id FK ihlaliyle 500 dondururdu, sozlesme 404 diyor.
    if oturum.get(Baglam, istek.baglam_id) is None:
        raise BulunamadiHatasi("Baglam bulunamadi.")

    uretilen: list[Gorev] = []
    for taslak in istek.taslaklar:
        uretilen.extend(
            gorev_olustur(
                oturum,
                kimlik,
                GorevOlusturma(
                    baslik=taslak.baslik,
                    aciklama=taslak.aciklama,
                    baglam_id=istek.baglam_id,
                    oncelik=taslak.oncelik,
                    termin=taslak.onerilen_termin,
                    kaynak=Kaynak.GENELGE,
                    iller=taslak.iller,
                    kriterler=[
                        KriterGirdisi(metin=k.metin, zorunlu=k.zorunlu) for k in taslak.kriterler
                    ],
                ),
            )
        )
    return uretilen
