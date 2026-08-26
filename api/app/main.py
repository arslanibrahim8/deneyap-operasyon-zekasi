"""FastAPI uygulama girisi.

Su an yalnizca saglik ucu tanimli — `make up` sonrasi servisin ayakta oldugu
dogrulanabilsin diye. Is mantigi buraya yazilmaz; route'lar app/api/routers/
altinda tanimlanir ve buradan dahil edilir.
"""

from __future__ import annotations

from fastapi import FastAPI

uygulama = FastAPI(
    title="DENEYAP Operasyon Zekasi",
    description="Gorevi takip etmez, gorevin yapilmasini saglar.",
    version="0.1.0",
)


@uygulama.get("/saglik", tags=["saglik"])
def saglik() -> dict[str, str]:
    """Kimlik dogrulama istemez. Ayakta olma kontrolu icin."""
    return {"durum": "ayakta", "surum": uygulama.version}


# Router'lar tanimlandikca buraya eklenir:
#   from app.api.routers import gorevler, oturum
#   uygulama.include_router(oturum.yonlendirici, prefix="/api/v1")
#   uygulama.include_router(gorevler.yonlendirici, prefix="/api/v1")
