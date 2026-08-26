"""Termin uyarıları ve bildirimler — CANLI. Kabul kriterleri 6.1, 6.2, 6.3, 6.4."""

from __future__ import annotations

from datetime import date, timedelta

import httpx
import pytest
from sqlalchemy import select

from app.core.veritabani import OturumUret
from app.models import Bildirim, Gorev, GorevOlayi, Kullanici
from app.services.tarama_servisi import tarama_calistir
from tests.duman.conftest import basliklar


@pytest.fixture(scope="module")
def tarama() -> dict:
    """Termini geçmiş bir görev üretip taramayı koşar."""
    with OturumUret() as oturum:
        gorev = oturum.scalar(
            select(Gorev).where(Gorev.durum == "bekliyor").order_by(Gorev.id).limit(1)
        )
        gorev.termin = date.today() - timedelta(days=4)
        yaklasan = oturum.scalars(
            select(Gorev).where(Gorev.durum == "bekliyor", Gorev.id != gorev.id).limit(1)
        ).first()
        yaklasan.termin = date.today() + timedelta(days=3)  # T-3
        oturum.commit()
        gecikecek_id, yaklasan_id = gorev.id, yaklasan.id
        sorumlu_id = gorev.sorumlu_id

    with OturumUret() as oturum:
        sonuc = tarama_calistir(oturum)
    return {
        "sonuc": sonuc,
        "gecikecek_id": gecikecek_id,
        "yaklasan_id": yaklasan_id,
        "sorumlu_id": sorumlu_id,
    }


# ── 6.1 · Otomatik Gecikti ────────────────────────────────────────────────
def test_termini_gecen_gorev_otomatik_gecikti_olur(tarama: dict):
    with OturumUret() as oturum:
        gorev = oturum.get(Gorev, tarama["gecikecek_id"])
        assert gorev.durum == "gecikti"


def test_gecikti_gecisini_SISTEM_yazdi(tarama: dict):
    """aktor_id NULL = Sistem. Kullanıcı işaretlemesiyle değil."""
    with OturumUret() as oturum:
        olay = oturum.scalars(
            select(GorevOlayi)
            .where(
                GorevOlayi.gorev_id == tarama["gecikecek_id"],
                GorevOlayi.yeni_durum == "gecikti",
            )
            .order_by(GorevOlayi.id.desc())
        ).first()
        assert olay is not None, "gecikti geçişi olay günlüğüne yazılmalı"
        assert olay.aktor_id is None, "sistem geçişinde aktör NULL olmalı"
        assert "otomatik" in (olay.aciklama or "").lower()


def test_olay_gunlugunde_sistem_olarak_gorunur(
    istemci: httpx.Client, merkez: dict, tarama: dict
):
    olaylar = istemci.get(
        f"/gorevler/{tarama['gecikecek_id']}/olaylar", headers=basliklar(merkez)
    ).json()["veriler"]
    gecikme = next(o for o in olaylar if o["yeni_durum"] == "gecikti")
    assert gecikme["aktor_ad"] == "Sistem"


# ── 6.2 · Yaklaşan termin işaretlenir ─────────────────────────────────────
def test_yaklasan_termin_isaretlenir(istemci: httpx.Client, merkez: dict, tarama: dict):
    g = istemci.get(
        f"/gorevler/{tarama['yaklasan_id']}", headers=basliklar(merkez)
    ).json()
    assert g["gun_farki"] == 3
    assert g["yaklasan_termin"] is True


def test_uzak_terminli_gorev_isaretlenmez(istemci: httpx.Client, merkez: dict):
    liste = istemci.get(
        "/gorevler", params={"boyut": 100}, headers=basliklar(merkez)
    ).json()["veriler"]
    uzaklar = [g for g in liste if g["gun_farki"] > 5 and g["durum"] != "tamamlandi"]
    assert all(not g["yaklasan_termin"] for g in uzaklar)


# ── 6.3 · Bildirim ilgili kullanıcıya düşer ve göreve gider ──────────────
def test_bildirim_ilgili_sorumluya_dustu(tarama: dict):
    with OturumUret() as oturum:
        b = oturum.scalars(
            select(Bildirim).where(Bildirim.gorev_id == tarama["gecikecek_id"])
        ).first()
        assert b is not None, "gecikme bildirimi üretilmeli"
        assert b.kullanici_id == tarama["sorumlu_id"]
        assert b.gorev_id == tarama["gecikecek_id"], "tıklanınca göreve gitmeli"


def test_bildirim_kuyrugu_kisisel(istemci: httpx.Client, tarama: dict):
    """Başka kullanıcının kuyruğunda görünmemeli."""
    with OturumUret() as oturum:
        sorumlu = oturum.get(Kullanici, tarama["sorumlu_id"])
        eposta = sorumlu.eposta
    y = istemci.post("/oturum/giris", json={"eposta": eposta, "parola": "demo1234"})
    bas = basliklar(y.json())
    bildirimler = istemci.get("/bildirimler", headers=bas).json()["veriler"]
    assert any(b["gorev_id"] == tarama["gecikecek_id"] for b in bildirimler)
    assert all(b["gorev_basligi"] for b in bildirimler), "bildirim görev başlığını taşımalı"


def test_tarama_idempotent_bildirim_cogaltmaz(tarama: dict):
    """Tarama 15 dakikada bir koşuyor; kuyruk şişmemeli."""
    with OturumUret() as oturum:
        once = oturum.scalar(
            select(Bildirim).where(Bildirim.gorev_id == tarama["gecikecek_id"])
        )
        sayi_once = len(
            list(
                oturum.scalars(
                    select(Bildirim).where(Bildirim.gorev_id == tarama["gecikecek_id"])
                )
            )
        )
        tarama_calistir(oturum)
        sayi_sonra = len(
            list(
                oturum.scalars(
                    select(Bildirim).where(Bildirim.gorev_id == tarama["gecikecek_id"])
                )
            )
        )
    assert once is not None
    assert sayi_once == sayi_sonra, "aynı bildirim tekrar üretilmemeli"


# ── 6.4 · Riskli ama henüz gecikmemiş ────────────────────────────────────
def test_riskli_gorevler_henuz_gecikmemis(istemci: httpx.Client, koordinator: dict):
    riskliler = istemci.get(
        "/gorevler", params={"riskli": True, "boyut": 20}, headers=basliklar(koordinator)
    ).json()["veriler"]
    assert riskliler, "seed riskli görev üretmeli"
    for g in riskliler:
        assert g["durum"] != "gecikti", "gecikmiş görev risk listesinde olmamalı"
        assert g["risk_skoru"] >= 40
