"""Sozlesme duman testleri — kayitli route'lar ile RBAC matrisi ortusuyor mu.

Bu dosyanin varlik sebebi tek bir kacak: bir route yazilip RBAC matrisine satir
EKLENMEZSE, rol_dogrula onu sessizce 403 ile reddeder. Endpoint calismaz ama
kimse fark etmez — "yetkiniz yok" mesaji dogru gorunur. Tersi daha kotudur:
matriste satiri olan ama route'u yazilmamis bir uc 404 doner ve kabul kriteri
1.2 duser (kriter 403 bekliyor).

Ayrica sayfalama standardini dogrular: ciplak dizi donen endpoint yoktur.
"""

from __future__ import annotations

import httpx
import pytest

from app.domain.yetki import ERISIM
from tests.duman.conftest import basliklar

TABAN_YOL = "/api/v1"

# Kimlik dogrulamasi istemeyen ve TABAN_YOL disinda duran tek uc.
MATRIS_DISI = {"GET /saglik"}


def _kayitli_uclar(istemci: httpx.Client) -> set[str]:
    """OpenAPI semasindan 'METOT /yol' kumesi. Yol parametreleri {id}'ye normalize edilir."""
    # istemci.base_url .../api/v1'e bakiyor; openapi.json koktedir.
    kok = str(istemci.base_url).rstrip("/").removesuffix(TABAN_YOL)
    y = httpx.get(f"{kok}/openapi.json", timeout=20)
    assert y.status_code == 200, y.text

    uclar: set[str] = set()
    for yol, metotlar in y.json()["paths"].items():
        sade = yol.replace(TABAN_YOL, "", 1) or "/"
        # {gorev_id} -> {id} · {kriter_id} -> {kid} · {belge_id}/{devir_id}/{bildirim_id} -> {id}
        sade = sade.replace("{kriter_id}", "{kid}")
        for ad in ("gorev_id", "belge_id", "devir_id", "bildirim_id"):
            sade = sade.replace("{" + ad + "}", "{id}")
        for metot in metotlar:
            if metot.upper() in ("GET", "POST", "PATCH", "PUT", "DELETE"):
                uclar.add(f"{metot.upper()} {sade}")
    return uclar


def test_her_kayitli_route_matriste_var(istemci: httpx.Client):
    """Matriste satiri olmayan endpoint EKLENMIS SAYILMAZ."""
    eksik = _kayitli_uclar(istemci) - set(ERISIM) - MATRIS_DISI
    assert not eksik, (
        f"Su uclar kodda var ama RBAC matrisinde yok: {sorted(eksik)}. "
        "Once 30-guvenlik-kvkk.md, sonra app/domain/yetki.py guncellenir."
    )


def test_matristeki_her_ucun_route_u_yazilmis(istemci: httpx.Client):
    """Route'u olmayan matris satiri 404 dondurur; kabul kriteri 1.2 403 bekliyor."""
    yazilmamis = set(ERISIM) - _kayitli_uclar(istemci) - MATRIS_DISI
    assert not yazilmamis, (
        f"Su uclar matriste var ama route yazilmamis: {sorted(yazilmamis)}. "
        "Il sorumlusu bunlari denedigi anda 403 yerine 404 alir ve kriter 1.2 duser."
    )


@pytest.mark.parametrize(
    "yol",
    [
        "/gorevler",
        "/sablonlar",
        "/bildirimler",
        "/belgeler",
        "/belgeler/celiskiler",
        "/raporlar/denetim-izi",
    ],
)
def test_liste_uclari_sayfa_zarfi_donuyor(istemci: httpx.Client, merkez, yonetici, bilgi, yol):
    """Ciplak dizi donen endpoint yoktur (20-api-sozlesmesi.md)."""
    # Her ucun matristeki en genis rolu ile cagrilir
    for oturum in (merkez, yonetici, bilgi):
        y = istemci.get(yol, params={"boyut": 1}, headers=basliklar(oturum))
        if y.status_code == 200:
            break
    else:
        pytest.fail(f"{yol} hicbir rolle 200 donmedi: {y.status_code} {y.text[:200]}")

    govde = y.json()
    assert isinstance(govde, dict), f"{yol} ciplak dizi donuyor"
    assert {"veriler", "sayfa", "boyut", "toplam"} <= set(govde), (
        f"{yol} sayfa zarfi eksik: {govde.keys()}"
    )
    assert isinstance(govde["veriler"], list)


def test_sayfa_boyutu_tavani_sessizce_kirpilmaz(istemci: httpx.Client, merkez):
    """Azami 100. Asan deger 422 doner, sessizce kirpilmaz."""
    y = istemci.get("/gorevler", params={"boyut": 500}, headers=basliklar(merkez))
    assert y.status_code == 422, y.text
    assert y.json()["hata"]["kod"] == "dogrulama_hatasi"
