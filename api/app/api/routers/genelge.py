"""Genelgeden toplu gorev uretimi — V1, AI.

Iki endpoint kasten ayri: uretim hicbir sey KAYDETMEZ, kaydetme ayri bir cagri.
Insan onay kapisi tam buradadir.
"""

from __future__ import annotations

from datetime import date

from fastapi import APIRouter, Depends

from app.api.deps import Oturum, yetki
from app.domain.yetki import Kimlik
from app.schemas.gorev import (
    GenelgeIstegi,
    GorevOzeti,
    TaslakYaniti,
    TopluGorevIstegi,
)
from app.schemas.ortak import Sayfa
from app.services import genelge_servisi, sunum

yonlendirici = APIRouter(tags=["genelge"])


@yonlendirici.post(
    "/taslaklar/genelgeden",
    response_model=TaslakYaniti,
    summary="Genelge metninden gorev taslaklari uret",
)
def taslak_uret(
    istek: GenelgeIstegi,
    oturum: Oturum,
    _: Kimlik = Depends(yetki("POST /taslaklar/genelgeden")),
) -> TaslakYaniti:
    """HICBIR SEY KAYDEDILMEZ. Yanit dogrudan /gorevler/toplu'ya gecirilmez;
    arayuz duzenlenebilir tablo gosterir, merkez operasyon duzeltip onaylar."""
    return genelge_servisi.taslaklari_uret(oturum, istek.metin, bugun=date.today())


@yonlendirici.post(
    "/gorevler/toplu",
    response_model=Sayfa[GorevOzeti],
    status_code=201,
    summary="Duzeltilmis taslaklari gorev olarak kaydet",
)
def toplu_olustur(
    istek: TopluGorevIstegi,
    oturum: Oturum,
    kimlik: Kimlik = Depends(yetki("POST /gorevler/toplu")),
) -> Sayfa[GorevOzeti]:
    kayitlar = genelge_servisi.toplu_olustur(oturum, kimlik, istek)
    return Sayfa(
        veriler=sunum.gorev_ozetleri(oturum, kayitlar, date.today()),
        sayfa=1,
        boyut=len(kayitlar),
        toplam=len(kayitlar),
    )
