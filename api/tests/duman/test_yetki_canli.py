"""Yetki ve kapsam — CANLI API uzerinde. Kabul kriterleri 1.2, 2.2, 2.3.

Juri bunu deneyecek: menude gizlemek yetmez, backend'de reddedilmeli.
"""

from __future__ import annotations

import httpx
import pytest

from tests.duman.conftest import basliklar


def test_kimliksiz_istek_401(istemci: httpx.Client):
    assert istemci.get("/gorevler").status_code == 401


def test_bozuk_jeton_401(istemci: httpx.Client):
    y = istemci.get("/gorevler", headers={"Authorization": "Bearer sahte.jeton.degeri"})
    assert y.status_code == 401
    assert y.json()["hata"]["kod"] == "kimlik_yok"


# ── 2.2 · İl sorumlusu yalnızca kendi ilini görür ─────────────────────────
def test_il_sorumlusu_yalnizca_kendi_ilini_listeler(istemci: httpx.Client, il_ankara: dict):
    y = istemci.get("/gorevler", params={"boyut": 100}, headers=basliklar(il_ankara))
    assert y.status_code == 200
    birimler = {g["birim_id"] for g in y.json()["veriler"]}
    assert birimler == {il_ankara["birim_id"]}, f"kapsam disina cikti: {birimler}"


def test_kapsam_genisletme_403(istemci: httpx.Client, il_ankara: dict, il_izmir: dict):
    y = istemci.get(
        "/gorevler", params={"birim_id": il_izmir["birim_id"]}, headers=basliklar(il_ankara)
    )
    assert y.status_code == 403
    assert y.json()["hata"]["kod"] == "kapsam_disi"


def test_baska_ilin_gorevine_dogrudan_erisim_403(
    istemci: httpx.Client, il_ankara: dict, il_izmir: dict
):
    """403 beklenir, 404 DEGIL: sozlesme boyle diyor."""
    izmir_gorev = istemci.get("/gorevler", params={"boyut": 1}, headers=basliklar(il_izmir))
    gorev_id = izmir_gorev.json()["veriler"][0]["id"]
    y = istemci.get(f"/gorevler/{gorev_id}", headers=basliklar(il_ankara))
    assert y.status_code == 403, f"404 dondu ise kriter 2.2 duser (geldi: {y.status_code})"
    assert y.json()["hata"]["kod"] == "kapsam_disi"


# ── 2.3 · Koordinatör çoklu il görür ──────────────────────────────────────
def test_koordinator_coklu_il_gorur(istemci: httpx.Client, koordinator: dict):
    y = istemci.get("/gorevler", params={"boyut": 100}, headers=basliklar(koordinator))
    assert len({g["il"] for g in y.json()["veriler"]}) > 1


# ── 1.2 · Merkez uçlarına il sorumlusu giremez ────────────────────────────
@pytest.mark.parametrize(
    "metot,yol,govde",
    [
        (
            "POST",
            "/gorevler",
            {
                "baslik": "x",
                "baglam_id": 1,
                "oncelik": "orta",
                "termin": "2026-12-01",
                "birim_id": 1,
                "sorumlu_id": 1,
            },
        ),
    ],
)
def test_il_sorumlusu_gorev_olusturamaz(
    istemci: httpx.Client, il_ankara: dict, metot: str, yol: str, govde: dict
):
    y = istemci.request(metot, yol, json=govde, headers=basliklar(il_ankara))
    assert y.status_code == 403
    assert y.json()["hata"]["kod"] == "yetki_yok"


def test_risk_skoru_il_sorumlusuna_kapali(istemci: httpx.Client, il_ankara: dict):
    gorev_id = istemci.get("/gorevler", params={"boyut": 1}, headers=basliklar(il_ankara)).json()[
        "veriler"
    ][0]["id"]
    y = istemci.get(f"/gorevler/{gorev_id}/risk", headers=basliklar(il_ankara))
    assert y.status_code == 403
    assert y.json()["hata"]["kod"] == "yetki_yok"


def test_sayfalama_siniri_asilirsa_422(istemci: httpx.Client, merkez: dict):
    y = istemci.get("/gorevler", params={"boyut": 500}, headers=basliklar(merkez))
    assert y.status_code == 422
    assert y.json()["hata"]["kod"] == "dogrulama_hatasi"
