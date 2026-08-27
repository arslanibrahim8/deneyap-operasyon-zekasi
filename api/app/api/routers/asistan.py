"""Asistan ve devir endpoint'leri — V1.

Kapsam kontrolu asistan_servisi icindeki gorev_getir() ile yapilir: il sorumlusu
baska ilin gorevine soru soramaz, URL ile denerse 403 alir.
"""

from __future__ import annotations

from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.api.deps import Oturum, SayfalamaBagi, yetki
from app.domain.yetki import Kimlik
from app.schemas.asistan import (
    AsistanYaniti,
    DevirCevabi,
    DevirYaniti,
    SoruGecmisiYaniti,
    SoruIstegi,
)
from app.schemas.ortak import Sayfa
from app.services import asistan_servisi

yonlendirici = APIRouter(tags=["asistan"])


@yonlendirici.post(
    "/gorevler/{gorev_id}/sorular",
    response_model=AsistanYaniti,
    summary="Goreve gomulu prosedur sorusu",
)
def soru_sor(
    gorev_id: int,
    istek: SoruIstegi,
    oturum: Oturum,
    kimlik: Kimlik = Depends(yetki("POST /gorevler/{id}/sorular")),
) -> AsistanYaniti:
    """Guven esigi altinda METIN URETILMEZ: durum 'devredildi', metin bos,
    soru koordinator kuyruguna duser."""
    return asistan_servisi.soru_sor(oturum, kimlik, gorev_id, istek.metin, bugun=date.today())


@yonlendirici.get(
    "/gorevler/{gorev_id}/sorular",
    response_model=Sayfa[SoruGecmisiYaniti],
    summary="Gorevin soru-yanit gecmisi",
)
def sorulari_listele(
    gorev_id: int,
    oturum: Oturum,
    kimlik: Kimlik = Depends(yetki("GET /gorevler/{id}/sorular")),
) -> Sayfa[SoruGecmisiYaniti]:
    """Sayfalama standardi: liste donduren her endpoint Sayfa zarfini kullanir,
    ciplak dizi donen endpoint yoktur (20-api-sozlesmesi.md)."""
    kayitlar = asistan_servisi.gorev_sorulari(oturum, kimlik, gorev_id)
    return Sayfa(veriler=kayitlar, sayfa=1, boyut=len(kayitlar), toplam=len(kayitlar))


@yonlendirici.get("/devirler", response_model=Sayfa[DevirYaniti], summary="Devir kuyrugu")
def devirleri_listele(
    oturum: Oturum,
    sayfalama: SayfalamaBagi,
    yalnizca_acik: Annotated[bool, Query()] = False,
    _: Kimlik = Depends(yetki("GET /devirler")),
) -> Sayfa[DevirYaniti]:
    kayitlar, toplam = asistan_servisi.devirleri_listele(
        oturum, sayfalama.atla, sayfalama.boyut, yalnizca_acik=yalnizca_acik
    )
    return Sayfa(
        veriler=kayitlar, sayfa=sayfalama.sayfa, boyut=sayfalama.boyut, toplam=toplam
    )


@yonlendirici.post(
    "/devirler/{devir_id}/cevap", response_model=DevirYaniti, summary="Devri cevapla"
)
def devir_cevapla(
    devir_id: int,
    istek: DevirCevabi,
    oturum: Oturum,
    kimlik: Kimlik = Depends(yetki("POST /devirler/{id}/cevap")),
) -> DevirYaniti:
    """Cevap, soruyu sorana bildirim olarak duser — devir bir kaybolma bicimi olmasin."""
    return asistan_servisi.devir_cevapla(oturum, kimlik, devir_id, istek)
