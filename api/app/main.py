"""FastAPI uygulama girisi.

Route'lar app/api/routers/ altinda tanimlanir ve buradan dahil edilir.
Is mantigi buraya yazilmaz.
"""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.hatalar import hatalari_kaydet
from app.api.routers import bildirimler, gorevler, oturum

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
uygulama.include_router(gorevler.yonlendirici, prefix=TABAN)
uygulama.include_router(bildirimler.yonlendirici, prefix=TABAN)


@uygulama.get("/saglik", tags=["saglik"])
def saglik() -> dict[str, str]:
    """Kimlik dogrulama istemez. Ayakta olma kontrolu icin."""
    return {"durum": "ayakta", "surum": uygulama.version}
