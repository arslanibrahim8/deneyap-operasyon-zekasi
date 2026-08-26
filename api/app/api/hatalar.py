"""Hata zarfi ve istisna donusturucular.

Sozlesmedeki bicim (20-api-sozlesmesi.md):
    {"hata": {"kod": "...", "mesaj": "...", "ayrinti": {...}}}

Domain istisnalari (YetkiHatasi, GecisHatasi) HTTP'yi bilmez; ceviriyi burasi yapar.
Boylece app/domain/ fastapi'den bagimsiz kalir.
"""

from __future__ import annotations

from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.domain.durum_makinesi import GecisHatasi
from app.domain.yetki import YetkiHatasi
from app.services.gorev_servisi import BulunamadiHatasi

# HTTP kodu -> sozlesmedeki varsayilan hata kodu
VARSAYILAN_KODLAR = {
    400: "gecersiz_istek",
    401: "kimlik_yok",
    403: "yetki_yok",
    404: "bulunamadi",
    409: "gecersiz_gecis",
    422: "dogrulama_hatasi",
}


def hata_yaniti(
    http_kodu: int, kod: str, mesaj: str, ayrinti: dict[str, Any] | None = None
) -> JSONResponse:
    return JSONResponse(
        status_code=http_kodu,
        content={"hata": {"kod": kod, "mesaj": mesaj, "ayrinti": ayrinti or {}}},
    )


def hatalari_kaydet(uygulama: FastAPI) -> None:
    @uygulama.exception_handler(YetkiHatasi)
    async def _yetki(_: Request, hata: YetkiHatasi) -> JSONResponse:
        return hata_yaniti(hata.http_kodu, hata.kod, hata.mesaj)

    @uygulama.exception_handler(GecisHatasi)
    async def _gecis(_: Request, hata: GecisHatasi) -> JSONResponse:
        return hata_yaniti(hata.http_kodu, hata.kod, hata.mesaj)

    @uygulama.exception_handler(BulunamadiHatasi)
    async def _bulunamadi(_: Request, hata: BulunamadiHatasi) -> JSONResponse:
        return hata_yaniti(hata.http_kodu, hata.kod, hata.mesaj)

    @uygulama.exception_handler(RequestValidationError)
    async def _dogrulama(_: Request, hata: RequestValidationError) -> JSONResponse:
        alanlar = {
            ".".join(str(p) for p in h.get("loc", ())[1:]): h.get("msg", "")
            for h in hata.errors()
        }
        return hata_yaniti(422, "dogrulama_hatasi", "Gonderilen veri dogrulanamadi.", alanlar)

    @uygulama.exception_handler(StarletteHTTPException)
    async def _http(_: Request, hata: StarletteHTTPException) -> JSONResponse:
        ayrinti = hata.detail
        if isinstance(ayrinti, dict) and "kod" in ayrinti:
            return hata_yaniti(hata.status_code, ayrinti["kod"], ayrinti.get("mesaj", ""))
        kod = VARSAYILAN_KODLAR.get(hata.status_code, "hata")
        return hata_yaniti(hata.status_code, kod, str(ayrinti))
