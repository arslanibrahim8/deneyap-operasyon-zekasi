"""Uçtan uca görev akışı — CANLI API. Kabul kriterleri 3.x, 4.x, 5.x.

Kapı 2'nin doğruladığı akış: görev oluştur → il sorumlusu açar → durum ilerler →
kriterler işaretlenir → görev kapanır → iz kalır.
"""

from __future__ import annotations

from datetime import date, timedelta

import httpx
import pytest

from tests.duman.conftest import basliklar


@pytest.fixture
def yeni_gorev(istemci: httpx.Client, merkez: dict, baglam_id: int) -> dict:
    """Üç ile aynı anda atanmış görev (kriter 3.2)."""
    y = istemci.post(
        "/gorevler",
        json={
            "baslik": "Uçtan uca test görevi",
            "aciklama": "Test amaçlı oluşturuldu.",
            "baglam_id": baglam_id,
            "oncelik": "yuksek",
            "termin": str(date.today() + timedelta(days=10)),
            "iller": ["Ankara", "İzmir", "Trabzon"],
            "kriterler": [
                {"metin": "Zorunlu kriter", "zorunlu": True},
                {"metin": "İsteğe bağlı kriter", "zorunlu": False},
            ],
        },
        headers=basliklar(merkez),
    )
    assert y.status_code == 201, y.text
    return y.json()


# ── 3.1, 3.2 · Görev oluşturma ve çoklu il ────────────────────────────────
def test_coklu_il_atamasi_il_basina_bir_satir(yeni_gorev: dict):
    assert yeni_gorev["toplam"] == 3
    assert {g["il"] for g in yeni_gorev["veriler"]} == {"Ankara", "İzmir", "Trabzon"}
    # Her satirin kendi birim_id ve sorumlu_id'si var
    assert len({g["birim_id"] for g in yeni_gorev["veriler"]}) == 3
    assert len({g["sorumlu_id"] for g in yeni_gorev["veriler"]}) == 3


def test_eksik_alan_422(istemci: httpx.Client, merkez: dict):
    y = istemci.post("/gorevler", json={"baslik": "eksik"}, headers=basliklar(merkez))
    assert y.status_code == 422
    assert y.json()["hata"]["kod"] == "dogrulama_hatasi"


def test_tanimsiz_il_404(istemci: httpx.Client, merkez: dict, baglam_id: int):
    y = istemci.post(
        "/gorevler",
        json={
            "baslik": "x",
            "baglam_id": baglam_id,
            "oncelik": "orta",
            "termin": str(date.today() + timedelta(days=5)),
            "iller": ["Atlantis"],
        },
        headers=basliklar(merkez),
    )
    assert y.status_code == 404


# ── 5.2, 5.3, 5.4 · Durum makinesi canlı ─────────────────────────────────
def test_aciklamasiz_gecis_422(istemci: httpx.Client, merkez: dict, yeni_gorev: dict):
    gid = yeni_gorev["veriler"][0]["id"]
    y = istemci.post(
        f"/gorevler/{gid}/durum", json={"yeni_durum": "devam_ediyor"}, headers=basliklar(merkez)
    )
    assert y.status_code == 422
    assert y.json()["hata"]["kod"] == "dogrulama_hatasi"


def test_bosluk_aciklama_da_reddedilir(istemci: httpx.Client, merkez: dict, yeni_gorev: dict):
    gid = yeni_gorev["veriler"][0]["id"]
    y = istemci.post(
        f"/gorevler/{gid}/durum",
        json={"yeni_durum": "devam_ediyor", "aciklama": "   "},
        headers=basliklar(merkez),
    )
    assert y.status_code == 422


def test_kullanici_gecikti_yazamaz(istemci: httpx.Client, merkez: dict, yeni_gorev: dict):
    gid = yeni_gorev["veriler"][0]["id"]
    y = istemci.post(
        f"/gorevler/{gid}/durum",
        json={"yeni_durum": "gecikti", "aciklama": "elle geciktirmek istiyorum"},
        headers=basliklar(merkez),
    )
    assert y.status_code == 409
    assert y.json()["hata"]["kod"] == "gecersiz_gecis"


def test_bekliyordan_dogrudan_tamamlandiya_gecilemez(
    istemci: httpx.Client, merkez: dict, yeni_gorev: dict
):
    gid = yeni_gorev["veriler"][0]["id"]
    y = istemci.post(
        f"/gorevler/{gid}/durum",
        json={"yeni_durum": "tamamlandi", "aciklama": "atlayarak kapatmak istiyorum"},
        headers=basliklar(merkez),
    )
    assert y.status_code == 409
    assert y.json()["hata"]["kod"] == "gecersiz_gecis"


def test_tam_akis_kapanis_kalite_kapisi_dahil(
    istemci: httpx.Client, koordinator: dict, yeni_gorev: dict
):
    """Kriter 5.4: zorunlu kriter işaretlenmeden Tamamlandı'ya geçilemez.

    Koordinatör ile koşuluyor: RBAC matrisinde kriter işaretleme İl Sorumlusu ve
    Koordinatör'de, Merkez Operasyon'da DEĞİL. Kabul kriterini işaretlemek işi
    yapanın sorumluluğu.
    """
    gid = yeni_gorev["veriler"][0]["id"]
    bas = basliklar(koordinator)

    # bekliyor -> devam_ediyor
    y = istemci.post(
        f"/gorevler/{gid}/durum",
        json={"yeni_durum": "devam_ediyor", "aciklama": "Çalışmaya başlandı."},
        headers=bas,
    )
    assert y.status_code == 200 and y.json()["durum"] == "devam_ediyor"

    # zorunlu kriter işaretlenmeden tamamlandı -> 409
    y = istemci.post(
        f"/gorevler/{gid}/durum",
        json={"yeni_durum": "tamamlandi", "aciklama": "Bitti."},
        headers=bas,
    )
    assert y.status_code == 409
    assert y.json()["hata"]["kod"] == "kriter_karsilanmadi"

    # kriterleri işaretle
    kriterler = istemci.get(f"/gorevler/{gid}/kriterler", headers=bas).json()["veriler"]
    zorunlu = next(k for k in kriterler if k["zorunlu"])
    y = istemci.patch(
        f"/gorevler/{gid}/kriterler/{zorunlu['id']}",
        json={"karsilandi": True, "gerekce": "Form eksiksiz dolduruldu."},
        headers=bas,
    )
    assert y.status_code == 200 and y.json()["karsilandi"] is True

    # şimdi tamamlanabilir
    y = istemci.post(
        f"/gorevler/{gid}/durum",
        json={"yeni_durum": "tamamlandi", "aciklama": "Belgeler merkeze iletildi."},
        headers=bas,
    )
    assert y.status_code == 200 and y.json()["durum"] == "tamamlandi"

    # tamamlandı terminal
    y = istemci.post(
        f"/gorevler/{gid}/durum",
        json={"yeni_durum": "bekliyor", "aciklama": "geri almak istiyorum"},
        headers=bas,
    )
    assert y.status_code == 409


# ── 4.1, 4.2 · Zaman çizelgesi ve denetim izi ────────────────────────────
def test_zaman_cizelgesi_kim_ne_zaman_ne_yapti(
    istemci: httpx.Client, merkez: dict, yeni_gorev: dict
):
    gid = yeni_gorev["veriler"][0]["id"]
    bas = basliklar(merkez)
    istemci.post(
        f"/gorevler/{gid}/durum",
        json={"yeni_durum": "devam_ediyor", "aciklama": "Başlandı."},
        headers=bas,
    )
    olaylar = istemci.get(f"/gorevler/{gid}/olaylar", headers=bas).json()["veriler"]
    assert len(olaylar) >= 2
    for o in olaylar:
        assert o["aktor_ad"], "her olayda kim yaptı bilgisi olmalı"
        assert o["zaman"], "her olayda ne zaman bilgisi olmalı"
    gecis = next(o for o in olaylar if o["tip"] == "durum_degisikligi")
    assert gecis["eski_durum"] == "bekliyor" and gecis["yeni_durum"] == "devam_ediyor"


def test_durum_patch_ile_degistirilemez(istemci: httpx.Client, merkez: dict, yeni_gorev: dict):
    """PATCH /gorevler/{id} gövdesinde durum kabul edilmez; sessizce yok sayılır."""
    gid = yeni_gorev["veriler"][0]["id"]
    bas = basliklar(merkez)
    y = istemci.patch(f"/gorevler/{gid}", json={"durum": "tamamlandi"}, headers=bas)
    assert y.status_code == 200
    assert y.json()["durum"] == "bekliyor", "durum PATCH ile değişmemeli"


# ── 4.3 · Pano tek ekranda ────────────────────────────────────────────────
def test_pano_satirinda_kim_hangi_durumda_kac_gun(istemci: httpx.Client, merkez: dict):
    y = istemci.get("/gorevler", params={"boyut": 5}, headers=basliklar(merkez))
    for g in y.json()["veriler"]:
        assert g["sorumlu_ad"] and g["il"] and g["durum"]
        assert isinstance(g["gun_farki"], int)


def test_sayfalama_zarfi(istemci: httpx.Client, merkez: dict):
    y = istemci.get("/gorevler", params={"sayfa": 2, "boyut": 10}, headers=basliklar(merkez))
    g = y.json()
    assert set(g) == {"veriler", "sayfa", "boyut", "toplam"}
    assert g["sayfa"] == 2 and g["boyut"] == 10 and g["toplam"] > 10


# ── 6.4 · Risk skoru gerekçeli ────────────────────────────────────────────
def test_risk_skoru_okunabilir_gerekce_dondurur(istemci: httpx.Client, koordinator: dict):
    bas = basliklar(koordinator)
    riskliler = istemci.get("/gorevler", params={"riskli": True, "boyut": 3}, headers=bas).json()[
        "veriler"
    ]
    assert riskliler, "seed riskli görev üretmeli"
    for g in riskliler:
        # Henüz gecikmemiş olmalı (kriter 6.4)
        assert g["durum"] != "gecikti"
        r = istemci.get(f"/gorevler/{g['id']}/risk", headers=bas).json()
        assert r["skor"] > 0
        assert r["gerekce_metni"].startswith("Bu görev riskli çünkü ")
        assert r["gerekce_metni"].endswith(".")
        assert any(c.isdigit() for c in r["gerekce_metni"]), "gerekçe sayı içermeli"
