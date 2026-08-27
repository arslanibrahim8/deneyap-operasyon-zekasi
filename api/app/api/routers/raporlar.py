"""Yonetici raporlari — madde 4, yonetici sekmesi.

Uc rapor uc ayri role acilir ve kesisimleri kasten dardir:
    /ozet            MO, KO, YY   — operasyon nasil gidiyor
    /denetim-izi     YY           — kim ne zaman ne yapti (append-only tablodan)
    /icerik-boslugu  BY, YY       — hangi kilavuz eksik

`/denetim-izi` yalnizca yetkili yoneticidedir: kabul kriteri 1.2 il sorumlusu
jetonuyla bu uca gidildiginde 403 bekliyor.
"""

from __future__ import annotations

from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.api.deps import Oturum, SayfalamaBagi, yetki
from app.domain.yetki import Kimlik, istenen_birim_dogrula
from app.schemas.ortak import Sayfa
from app.schemas.rapor import DenetimSatiri, IcerikBoslugRaporu, OzetRaporu
from app.services import rapor_servisi

yonlendirici = APIRouter(prefix="/raporlar", tags=["raporlar"])


@yonlendirici.get("/ozet", response_model=OzetRaporu, summary="Operasyon ozeti")
def ozet(
    oturum: Oturum,
    kimlik: Kimlik = Depends(yetki("GET /raporlar/ozet")),
) -> OzetRaporu:
    """Her sayi tablodan sayilir; il risk skoru gerekce cumlesiyle birlikte doner."""
    return rapor_servisi.ozet(oturum, bugun=date.today())


@yonlendirici.get(
    "/denetim-izi", response_model=Sayfa[DenetimSatiri], summary="Denetim izi"
)
def denetim_izi(
    oturum: Oturum,
    sayfalama: SayfalamaBagi,
    gorev_id: Annotated[int | None, Query()] = None,
    birim_id: Annotated[int | None, Query()] = None,
    kimlik: Kimlik = Depends(yetki("GET /raporlar/denetim-izi")),
) -> Sayfa[DenetimSatiri]:
    """gorev_olayi append-only; rapor yalnizca okur, silme/guncelleme ucu yoktur."""
    kayitlar, toplam = rapor_servisi.denetim_izi(
        oturum,
        sayfalama.atla,
        sayfalama.boyut,
        gorev_id=gorev_id,
        # birim_id bir DARALTMADIR; kapsam disina cikarsa 403
        birim_id=istenen_birim_dogrula(kimlik, birim_id),
    )
    return Sayfa(veriler=kayitlar, sayfa=sayfalama.sayfa, boyut=sayfalama.boyut, toplam=toplam)


@yonlendirici.get(
    "/icerik-boslugu", response_model=IcerikBoslugRaporu, summary="Icerik boslugu"
)
def icerik_boslugu(
    oturum: Oturum,
    kimlik: Kimlik = Depends(yetki("GET /raporlar/icerik-boslugu")),
) -> IcerikBoslugRaporu:
    """Gercekten sorulmus ve cevaplanamamis sorulardan sayilir; tahmin yok."""
    return rapor_servisi.icerik_boslugu(oturum, bugun=date.today())
