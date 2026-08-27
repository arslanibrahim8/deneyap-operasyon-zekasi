"""Gorev sablonu servisi — kabul kriteri 3.3.

Yonetim ekrani YOK; sablonlar seed'den gelir. Sablon iki sey tasir: hazir kabul
kriterleri ve varsayilan sure. Sablondan uretilen gorev ikisini de devralir —
kriteri devralmayan bir sablon, kapanis kalite kapisini bos birakir.
"""

from __future__ import annotations

from datetime import date, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.domain.enums import Kaynak
from app.domain.yetki import Kimlik
from app.models import Gorev, GorevSablonu
from app.schemas.gorev import (
    GorevOlusturma,
    KriterGirdisi,
    SablondanGorev,
    SablonYaniti,
)
from app.services.gorev_servisi import BulunamadiHatasi, gorev_olustur


def _yanit(sablon: GorevSablonu) -> SablonYaniti:
    return SablonYaniti(
        id=sablon.id,
        ad=sablon.ad,
        varsayilan_kriterler=[
            KriterGirdisi(metin=k["metin"], zorunlu=bool(k.get("zorunlu", False)))
            for k in sablon.varsayilan_kriterler
        ],
        varsayilan_sure=sablon.varsayilan_sure,
    )


def sablonlari_listele(oturum: Session, atla: int, boyut: int) -> tuple[list[SablonYaniti], int]:
    toplam = oturum.scalar(select(func.count()).select_from(GorevSablonu)) or 0
    kayitlar = list(
        oturum.scalars(
            select(GorevSablonu).order_by(GorevSablonu.ad.asc()).offset(atla).limit(boyut)
        )
    )
    return [_yanit(s) for s in kayitlar], int(toplam)


def sablondan_uret(oturum: Session, kimlik: Kimlik, istek: SablondanGorev) -> list[Gorev]:
    """Sablonu goreve donusturur ve gorev_olustur'a devreder.

    Coklu il atamasi, olay kaydi ve maskeleme tek yerde kalsin diye burada
    kopyalanmaz: uretilen govde gorev_olustur'a verilir (kriter 3.2 orada).
    """
    sablon = oturum.get(GorevSablonu, istek.sablon_id)
    if sablon is None:
        raise BulunamadiHatasi("Sablon bulunamadi.")

    termin = istek.termin or date.today() + timedelta(days=sablon.varsayilan_sure)
    govde = GorevOlusturma(
        baslik=sablon.ad,
        aciklama=f"“{sablon.ad}” şablonundan üretildi. Varsayılan süre "
        f"{sablon.varsayilan_sure} gün.",
        baglam_id=istek.baglam_id,
        oncelik=istek.oncelik,
        termin=termin,
        kaynak=Kaynak.MANUEL,
        kriterler=[
            KriterGirdisi(metin=k["metin"], zorunlu=bool(k.get("zorunlu", False)))
            for k in sablon.varsayilan_kriterler
        ],
        iller=istek.iller,
    )
    return gorev_olustur(oturum, kimlik, govde)
