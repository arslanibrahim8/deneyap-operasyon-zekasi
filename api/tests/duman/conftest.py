"""Canli API'ye karsi kosan duman testleri icin fiksturler.

Bu testler AYAKTA bir yigin ister (make up + make seed). `make test` bunlari
konteyner icinde kosar; `make test-hizli` KOSMAZ — commit oncesi hook yavaslamasin.
"""

from __future__ import annotations

import os

import httpx
import pytest

TABAN = os.getenv("DUMAN_TABAN", "http://localhost:8000/api/v1")

HESAPLAR = {
    "merkez": "merkez@deneyap.test",
    "koordinator": "koordinator@deneyap.test",
    "bilgi": "bilgi@deneyap.test",
    "yonetici": "yonetici@deneyap.test",
}


@pytest.fixture(scope="session")
def istemci() -> httpx.Client:
    with httpx.Client(base_url=TABAN, timeout=20) as c:
        try:
            c.get("/oturum/ben")
        except httpx.ConnectError:
            pytest.skip("API ayakta degil (make up)")
        yield c


def _giris(istemci: httpx.Client, eposta: str) -> dict:
    y = istemci.post(
        "/oturum/giris",
        json={"eposta": eposta, "parola": os.getenv("SEED_DEMO_PAROLA", "demo1234")},
    )
    assert y.status_code == 200, y.text
    return y.json()


@pytest.fixture(scope="session")
def merkez(istemci: httpx.Client) -> dict:
    return _giris(istemci, HESAPLAR["merkez"])


@pytest.fixture(scope="session")
def koordinator(istemci: httpx.Client) -> dict:
    return _giris(istemci, HESAPLAR["koordinator"])


@pytest.fixture(scope="session")
def yonetici(istemci: httpx.Client) -> dict:
    return _giris(istemci, HESAPLAR["yonetici"])


@pytest.fixture(scope="session")
def bilgi(istemci: httpx.Client) -> dict:
    return _giris(istemci, HESAPLAR["bilgi"])


@pytest.fixture(scope="session")
def il_ankara(istemci: httpx.Client, merkez: dict) -> dict:
    """Ankara il sorumlusu."""
    y = istemci.get(
        "/gorevler", params={"il": "Ankara", "boyut": 1}, headers=basliklar(merkez)
    )
    assert y.status_code == 200, y.text
    sorumlu_id = y.json()["veriler"][0]["sorumlu_id"]
    birim_id = y.json()["veriler"][0]["birim_id"]
    return _giris(istemci, f"il{birim_id}@deneyap.test") | {"sorumlu_id": sorumlu_id}


@pytest.fixture(scope="session")
def il_izmir(istemci: httpx.Client, merkez: dict) -> dict:
    y = istemci.get("/gorevler", params={"il": "İzmir", "boyut": 1}, headers=basliklar(merkez))
    birim_id = y.json()["veriler"][0]["birim_id"]
    return _giris(istemci, f"il{birim_id}@deneyap.test")


def basliklar(oturum: dict) -> dict[str, str]:
    return {"Authorization": f"Bearer {oturum['erisim_jetonu']}"}
