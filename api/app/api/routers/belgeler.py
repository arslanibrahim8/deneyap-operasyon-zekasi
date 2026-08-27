"""Kaynak kutuphanesi endpoint'leri — V1.

Belge SILINMEZ, surumlenir. Bu yuzden DELETE ucu yok ve olmayacak: eski surum
`PATCH /belgeler/{id}` ile pasife alinir, kayitta kalir. Celiski uyarisi
("eski surumde %25 idi, yururlukteki %20") ancak eski surum durursa uretilebilir.

Yazma yetkisi YALNIZCA bilgi yoneticisindedir; merkez operasyon bile kilavuz
yukleyemez. Surum/gecerlilik disiplini tek elde kalir (RBAC matrisi).
"""

from __future__ import annotations

from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.api.deps import Oturum, SayfalamaBagi, yetki
from app.domain.yetki import Kimlik
from app.schemas.belge import BelgeGuncelleme, BelgeYaniti, BelgeYukleme
from app.schemas.ortak import Sayfa
from app.services import belge_servisi

yonlendirici = APIRouter(prefix="/belgeler", tags=["belgeler"])


@yonlendirici.get("", response_model=Sayfa[BelgeYaniti], summary="Belgeleri listele")
def listele(
    oturum: Oturum,
    sayfalama: SayfalamaBagi,
    baglam_id: Annotated[int | None, Query()] = None,
    aktif: Annotated[bool | None, Query()] = None,
    kimlik: Kimlik = Depends(yetki("GET /belgeler")),
) -> Sayfa[BelgeYaniti]:
    kayitlar, toplam = belge_servisi.belgeleri_listele(
        oturum, sayfalama.atla, sayfalama.boyut, baglam_id=baglam_id, aktif=aktif
    )
    return Sayfa(veriler=kayitlar, sayfa=sayfalama.sayfa, boyut=sayfalama.boyut, toplam=toplam)


@yonlendirici.get(
    "/celiskiler", response_model=Sayfa[dict], summary="Surum celiskisi taramasi"
)
def celiskiler(
    oturum: Oturum,
    kimlik: Kimlik = Depends(yetki("GET /belgeler/celiskiler")),
) -> Sayfa[dict]:
    """Ayni konuda farkli sayisal deger veren iki maddeyi bulur.

    Pasif surumler de taranir: celiskinin yarisi zaten eski surumdedir.
    Yol `/{belge_id}` deseninden ONCE tanimlanmalidir; yoksa "celiskiler"
    bir belge id'si sanilip 422 doner.
    """
    kayitlar = belge_servisi.celiskileri_tara(oturum, bugun=date.today())
    return Sayfa(veriler=kayitlar, sayfa=1, boyut=len(kayitlar), toplam=len(kayitlar))


@yonlendirici.post("", response_model=BelgeYaniti, status_code=201, summary="Belge yukle")
def yukle(
    istek: BelgeYukleme,
    oturum: Oturum,
    kimlik: Kimlik = Depends(yetki("POST /belgeler")),
) -> BelgeYaniti:
    """Yukleme + bolumleme + indeksleme tek islemde. Ayni addaki aktif surum pasife alinir."""
    return belge_servisi.belge_yukle(oturum, istek)


@yonlendirici.patch("/{belge_id}", response_model=BelgeYaniti, summary="Pasife al")
def guncelle(
    belge_id: int,
    istek: BelgeGuncelleme,
    oturum: Oturum,
    kimlik: Kimlik = Depends(yetki("PATCH /belgeler/{id}")),
) -> BelgeYaniti:
    """Silme YOK. Yalnizca `aktif` ve `gecerli_bitis` degisir."""
    return belge_servisi.belge_guncelle(oturum, belge_id, istek)
