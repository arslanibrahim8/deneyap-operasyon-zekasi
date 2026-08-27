"""Gorev sablonu endpoint'leri — kabul kriteri 3.3.

Yonetim ekrani YOK: sablon olusturma/silme ucu bilerek acilmadi. Uc hazir sablon
seed'den gelir; sablon yonetimi alti zorunlu maddenin disindadir.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import Oturum, SayfalamaBagi, yetki
from app.domain.yetki import Kimlik
from app.schemas.gorev import SablonYaniti
from app.schemas.ortak import Sayfa
from app.services import sablon_servisi

yonlendirici = APIRouter(prefix="/sablonlar", tags=["sablonlar"])


@yonlendirici.get("", response_model=Sayfa[SablonYaniti], summary="Sablonlari listele")
def listele(
    oturum: Oturum,
    sayfalama: SayfalamaBagi,
    kimlik: Kimlik = Depends(yetki("GET /sablonlar")),
) -> Sayfa[SablonYaniti]:
    kayitlar, toplam = sablon_servisi.sablonlari_listele(
        oturum, sayfalama.atla, sayfalama.boyut
    )
    return Sayfa(veriler=kayitlar, sayfa=sayfalama.sayfa, boyut=sayfalama.boyut, toplam=toplam)
