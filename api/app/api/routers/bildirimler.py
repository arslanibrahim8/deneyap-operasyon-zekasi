"""Bildirim endpoint'leri — madde 6."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import Oturum, SayfalamaBagi, yetki
from app.domain.yetki import Kimlik
from app.schemas.bildirim import BildirimYaniti
from app.schemas.ortak import Sayfa
from app.services import bildirim_servisi

yonlendirici = APIRouter(prefix="/bildirimler", tags=["bildirimler"])


@yonlendirici.get("", response_model=Sayfa[BildirimYaniti], summary="Bildirimlerim")
def listele(
    oturum: Oturum,
    sayfalama: SayfalamaBagi,
    kimlik: Kimlik = Depends(yetki("GET /bildirimler")),
) -> Sayfa[BildirimYaniti]:
    """Yalnizca cagiranin bildirimleri. Kapsam birim degil kullanici bazli."""
    kayitlar, toplam = bildirim_servisi.bildirimleri_listele(
        oturum, kimlik, sayfalama.atla, sayfalama.boyut
    )
    return Sayfa(
        veriler=kayitlar, sayfa=sayfalama.sayfa, boyut=sayfalama.boyut, toplam=toplam
    )


@yonlendirici.post("/{bildirim_id}/okundu", status_code=204, summary="Okundu isaretle")
def okundu(
    bildirim_id: int,
    oturum: Oturum,
    kimlik: Kimlik = Depends(yetki("POST /bildirimler/{id}/okundu")),
) -> None:
    bildirim_servisi.okundu_isaretle(oturum, kimlik, bildirim_id)
