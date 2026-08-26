"""Kimlik, rol ve kapsam dependency'leri.

Her route IKI bagimsiz kontrol alir; biri digerinin yerine gecmez:

    yetki("GET /gorevler")   -> 403 yetki_yok    (RBAC matrisindeki erisim sutunu)
    kapsam_dogrula(...)      -> 403 kapsam_disi  (satir seviyesi kisit)

Kapsam jetondan turetilir, istekten degil. Istekteki birim_id bir DARALTMADIR;
kapsami genisletemez. Kapsam kontrolu sorgunun WHERE'ine girer — tum kayitlari
cekip Python'da elemek yasaktir.

Baglayici referans: .claude/rules/30-guvenlik-kvkk.md (RBAC matrisi)
"""

from __future__ import annotations

from collections.abc import Callable, Iterator
from typing import Annotated

from fastapi import Depends, Header, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.guvenlik import jeton_coz
from app.core.veritabani import oturum_al
from app.domain.enums import BirimTuru, Rol
from app.domain.yetki import Kimlik, rol_dogrula

Oturum = Annotated[Session, Depends(oturum_al)]


def mevcut_kimlik(authorization: Annotated[str | None, Header()] = None) -> Kimlik:
    """Authorization: Bearer <jeton> basligindan kimligi cozer."""
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(401, {"kod": "kimlik_yok", "mesaj": "Oturum jetonu gonderilmedi."})
    yuk = jeton_coz(authorization.split(" ", 1)[1].strip())
    if yuk is None:
        raise HTTPException(
            401, {"kod": "kimlik_yok", "mesaj": "Oturum jetonu gecersiz veya suresi dolmus."}
        )
    return Kimlik(
        kullanici_id=int(yuk["sub"]),
        rol=Rol(yuk["rol"]),
        birim_id=int(yuk["birim_id"]),
        birim_tur=BirimTuru(yuk["birim_tur"]),
    )


KimlikBagi = Annotated[Kimlik, Depends(mevcut_kimlik)]


def yetki(endpoint: str) -> Callable[[Kimlik], Kimlik]:
    """RBAC matrisine gore rol kontrolu yapan dependency uretir.

    Kullanim:  kimlik: Kimlik = Depends(yetki("POST /gorevler"))
    Endpoint anahtari matristeki satirla BIREBIR ayni yazilir.
    """

    def _kontrol(kimlik: KimlikBagi) -> Kimlik:
        rol_dogrula(kimlik, endpoint)  # YetkiHatasi -> 403, handler ceviriyor
        return kimlik

    return _kontrol


class Sayfalama:
    """Sayfalama standardi: sayfa 1'den baslar, boyut azami 100.

    Asan deger 422 doner, sessizce kirpilmaz.
    """

    def __init__(
        self,
        sayfa: Annotated[int, Query(ge=1)] = 1,
        boyut: Annotated[int, Query(ge=1, le=100)] = 25,
    ) -> None:
        self.sayfa = sayfa
        self.boyut = boyut

    @property
    def atla(self) -> int:
        return (self.sayfa - 1) * self.boyut


SayfalamaBagi = Annotated[Sayfalama, Depends(Sayfalama)]


def _oturum() -> Iterator[Session]:  # pragma: no cover — geriye donuk uyumluluk
    yield from oturum_al()
