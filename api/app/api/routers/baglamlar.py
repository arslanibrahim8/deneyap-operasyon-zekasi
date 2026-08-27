"""Baglam endpoint'leri — program ve yarisma listesi.

Yalnizca okuma. Baglam yonetimi ekrani YOK: iki baglam seed'den gelir ve alti
zorunlu maddenin disindadir. Il sorumlusu bu uca erisemez cunku gorev
olusturmaz; gordugu gorevin baglami zaten gorev govdesinde gelir.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import select

from app.api.deps import Oturum, yetki
from app.domain.yetki import Kimlik
from app.models import Baglam
from app.schemas.baglam import BaglamYaniti
from app.schemas.ortak import Sayfa

yonlendirici = APIRouter(prefix="/baglamlar", tags=["baglamlar"])


@yonlendirici.get("", response_model=Sayfa[BaglamYaniti], summary="Baglamlari listele")
def listele(
    oturum: Oturum,
    kimlik: Kimlik = Depends(yetki("GET /baglamlar")),
) -> Sayfa[BaglamYaniti]:
    kayitlar = [
        BaglamYaniti(id=b.id, tur=b.tur, ad=b.ad, donem=b.donem)
        for b in oturum.scalars(select(Baglam).order_by(Baglam.tur, Baglam.ad))
    ]
    return Sayfa(veriler=kayitlar, sayfa=1, boyut=len(kayitlar), toplam=len(kayitlar))
