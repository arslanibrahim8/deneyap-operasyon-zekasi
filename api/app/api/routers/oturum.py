"""Oturum ve kimlik — madde 1.

Giris ayri ekran degildir; rol yonlendirmesi /oturum/ben yanitindan yapilir.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select

from app.api.deps import Oturum, yetki
from app.domain.yetki import Kimlik
from app.core.guvenlik import jeton_uret, parola_dogrula
from app.models import Kullanici
from app.schemas.oturum import BenYaniti, GirisIstegi, GirisYaniti

yonlendirici = APIRouter(tags=["oturum"])


@yonlendirici.post("/oturum/giris", response_model=GirisYaniti, summary="Giris yap")
def giris(istek: GirisIstegi, oturum: Oturum) -> GirisYaniti:
    kullanici = oturum.scalar(select(Kullanici).where(Kullanici.eposta == istek.eposta))
    # Kullanici yok ile parola yanlis ayni yaniti verir: hesap sayimi engellenir
    if kullanici is None or not parola_dogrula(istek.parola, kullanici.parola_ozeti):
        raise HTTPException(401, {"kod": "kimlik_yok", "mesaj": "E-posta veya parola hatali."})
    return GirisYaniti(
        erisim_jetonu=jeton_uret(
            kullanici_id=kullanici.id,
            rol=kullanici.rol,
            birim_id=kullanici.birim_id,
            birim_tur=kullanici.birim.tur,
        ),
        rol=kullanici.rol,
        birim_id=kullanici.birim_id,
        ad=kullanici.ad,
        il=kullanici.birim.il,
    )


@yonlendirici.get("/oturum/ben", response_model=BenYaniti, summary="Oturumdaki kullanici")
def ben(oturum: Oturum, kimlik: Kimlik = Depends(yetki("GET /oturum/ben"))) -> BenYaniti:
    kullanici = oturum.get(Kullanici, kimlik.kullanici_id)
    if kullanici is None:
        raise HTTPException(401, {"kod": "kimlik_yok", "mesaj": "Kullanici bulunamadi."})
    return BenYaniti(
        id=kullanici.id,
        ad=kullanici.ad,
        eposta=kullanici.eposta,
        rol=kullanici.rol,
        birim_id=kullanici.birim_id,
        birim_tur=kullanici.birim.tur,
        il=kullanici.birim.il,
    )
