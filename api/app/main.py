"""FastAPI uygulama girisi.

Route'lar app/api/routers/ altinda tanimlanir ve buradan dahil edilir.
Is mantigi buraya yazilmaz.
"""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.hatalar import hatalari_kaydet
from app.api.routers import (
    asistan,
    baglamlar,
    belgeler,
    bildirimler,
    genelge,
    gorevler,
    oturum,
    raporlar,
    sablonlar,
)

TABAN = "/api/v1"

uygulama = FastAPI(
    title="DENEYAP Operasyon Zekasi",
    description="Gorevi takip etmez, gorevin yapilmasini saglar.",
    version="0.1.0",
)

# Gelistirmede arayuz ayri portta calisiyor
uygulama.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

hatalari_kaydet(uygulama)

uygulama.include_router(oturum.yonlendirici, prefix=TABAN)
uygulama.include_router(baglamlar.yonlendirici, prefix=TABAN)
# sablonlar ve genelge, gorevler'DEN ONCE: /gorevler/toplu ve /gorevler/sablondan
# yollari /gorevler/{gorev_id} kalibina takilmasin.
uygulama.include_router(sablonlar.yonlendirici, prefix=TABAN)
uygulama.include_router(genelge.yonlendirici, prefix=TABAN)
uygulama.include_router(gorevler.yonlendirici, prefix=TABAN)
uygulama.include_router(asistan.yonlendirici, prefix=TABAN)
uygulama.include_router(belgeler.yonlendirici, prefix=TABAN)
uygulama.include_router(bildirimler.yonlendirici, prefix=TABAN)
uygulama.include_router(raporlar.yonlendirici, prefix=TABAN)


@uygulama.get("/saglik", tags=["saglik"])
def saglik() -> dict[str, object]:
    """Kimlik dogrulama istemez. Ayakta olma kontrolu icin.

    `yapay_zeka` alani yerel model ucunun durumunu tasir. Model BAGLI OLMASA DA
    urun eksiksiz calisir; arayuz bu alana bakip "kural motoru" rozetini gosterir.
    """
    from app.services.model_istemcisi import durum as model_durumu

    m = model_durumu()
    return {
        "durum": "ayakta",
        "surum": uygulama.version,
        "yapay_zeka": {
            "model_hazir": m.hazir,
            "uc": m.uc,
            "model": m.model,
            "gomme_modeli": m.gomme_modeli,
            "sebep": m.sebep,
            # Model olmasa da calisan, kural tabanli guvenceler
            "kural_motoru": "etkin",
        },
    }
