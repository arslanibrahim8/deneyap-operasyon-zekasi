"""Rol ve il/birim kapsam kontrolü — TDD zorunlu alan (b).

Bağlayıcı referans: .claude/rules/30-guvenlik-kvkk.md RBAC matrisi.
Kabul kriterleri 1.2, 2.2, 2.3.
"""

from __future__ import annotations

import pytest

from app.domain.enums import BirimTuru, Rol
from app.domain.yetki import (
    ERISIM,
    Kimlik,
    YetkiHatasi,
    istenen_birim_dogrula,
    kapsam_birim_filtresi,
    kapsam_dogrula,
    rol_dogrula,
    sahiplik_dogrula,
)

ANKARA, IZMIR, MERKEZ = 6, 34, 1


def il_sorumlusu(birim_id: int = ANKARA) -> Kimlik:
    return Kimlik(12, Rol.IL_SORUMLUSU, birim_id, BirimTuru.IL)


def merkez(rol: Rol = Rol.MERKEZ_OPERASYON) -> Kimlik:
    return Kimlik(1, rol, MERKEZ, BirimTuru.MERKEZ)


# ── 2.2 · İl sorumlusu yalnızca kendi ilini görür ─────────────────────────
def test_il_sorumlusu_kendi_birimine_erisir():
    kapsam_dogrula(il_sorumlusu(ANKARA), ANKARA)


def test_il_sorumlusu_baska_birime_erisemez():
    with pytest.raises(YetkiHatasi) as h:
        kapsam_dogrula(il_sorumlusu(ANKARA), IZMIR)
    assert h.value.kod == "kapsam_disi"
    assert h.value.http_kodu == 403, (
        "sözleşme 403 diyor; 404 kaydın varlığını gizler ama kriter düşer"
    )


def test_kapsam_filtresi_il_sorumlusunu_kendi_birimine_kilitler():
    assert kapsam_birim_filtresi(il_sorumlusu(ANKARA)) == ANKARA


def test_kapsam_genisletme_denemesi_reddedilir():
    with pytest.raises(YetkiHatasi) as h:
        istenen_birim_dogrula(il_sorumlusu(ANKARA), IZMIR)
    assert h.value.kod == "kapsam_disi"


def test_kendi_birimini_parametreyle_istemek_serbest():
    assert istenen_birim_dogrula(il_sorumlusu(ANKARA), ANKARA) == ANKARA


def test_parametresiz_istek_kapsama_daraltilir():
    assert istenen_birim_dogrula(il_sorumlusu(ANKARA), None) == ANKARA


# ── 2.3 · Koordinatör çoklu il görür ──────────────────────────────────────
@pytest.mark.parametrize("rol", [Rol.KOORDINATOR, Rol.MERKEZ_OPERASYON, Rol.YETKILI_YONETICI])
def test_merkez_birimi_tum_illeri_gorur(rol):
    kapsam_dogrula(merkez(rol), IZMIR)
    kapsam_dogrula(merkez(rol), ANKARA)
    assert kapsam_birim_filtresi(merkez(rol)) is None


def test_merkez_istedigi_ile_daraltabilir():
    assert istenen_birim_dogrula(merkez(Rol.KOORDINATOR), IZMIR) == IZMIR


# ── 1.2 · Rol bazlı endpoint erişimi — matrisin tamamı ────────────────────
def test_matris_bos_degil():
    assert len(ERISIM) >= 25, "RBAC matrisindeki endpoint'lerin tamamı kodda olmalı"


@pytest.mark.parametrize("endpoint", sorted(ERISIM))
def test_izinli_roller_gecer_izinsizler_403_alir(endpoint):
    izinli = ERISIM[endpoint]
    for rol in Rol:
        kimlik = il_sorumlusu() if rol is Rol.IL_SORUMLUSU else merkez(rol)
        if rol in izinli:
            rol_dogrula(kimlik, endpoint)
        else:
            with pytest.raises(YetkiHatasi) as h:
                rol_dogrula(kimlik, endpoint)
            assert h.value.kod == "yetki_yok"
            assert h.value.http_kodu == 403


@pytest.mark.parametrize(
    "endpoint",
    [
        "POST /gorevler",
        "POST /gorevler/sablondan",
        "POST /taslaklar/genelgeden",
        "POST /gorevler/toplu",
        "GET /sablonlar",
        "GET /devirler",
        "POST /devirler/{id}/cevap",
        "GET /raporlar/denetim-izi",
        "GET /raporlar/icerik-boslugu",
        "GET /gorevler/{id}/risk",
        "GET /belgeler",
        "POST /belgeler",
        "PATCH /belgeler/{id}",
        "PATCH /gorevler/{id}",
    ],
)
def test_il_sorumlusu_merkez_endpointlerine_giremez(endpoint):
    """Jüri URL'yi elle yazacak. Menüde gizlemek yetmez."""
    with pytest.raises(YetkiHatasi) as h:
        rol_dogrula(il_sorumlusu(), endpoint)
    assert h.value.kod == "yetki_yok"


def test_risk_skoru_il_sorumlusuna_kapali():
    assert Rol.IL_SORUMLUSU not in ERISIM["GET /gorevler/{id}/risk"]


def test_belge_yazma_yalnizca_bilgi_yoneticisinde():
    for e in ("POST /belgeler", "PATCH /belgeler/{id}"):
        assert ERISIM[e] == frozenset({Rol.BILGI_YONETICISI})


def test_denetim_izi_yalnizca_yetkili_yoneticide():
    assert ERISIM["GET /raporlar/denetim-izi"] == frozenset({Rol.YETKILI_YONETICI})


def test_oturum_uclari_tum_rollere_acik():
    for e in ("POST /oturum/giris", "GET /oturum/ben"):
        assert ERISIM[e] == frozenset(Rol)


# ── Bildirim sahipliği: birim değil, kullanıcı bazlı ──────────────────────
def test_kullanici_kendi_bildirimini_okur():
    sahiplik_dogrula(il_sorumlusu(), 12)


def test_baskasinin_bildirimi_okunamaz():
    with pytest.raises(YetkiHatasi) as h:
        sahiplik_dogrula(il_sorumlusu(), 99)
    assert h.value.kod == "kapsam_disi"


def test_merkez_bile_baskasinin_bildirimini_okuyamaz():
    """Bildirim kuyruğu kişiseldir; merkez birimi olmak yetki vermez."""
    with pytest.raises(YetkiHatasi):
        sahiplik_dogrula(merkez(), 99)


# ── Bilinmeyen endpoint sessizce geçmemeli ────────────────────────────────
def test_matriste_olmayan_endpoint_reddedilir():
    with pytest.raises(YetkiHatasi) as h:
        rol_dogrula(merkez(), "GET /kayitli-olmayan-uc")
    assert h.value.kod == "yetki_yok"


# ── V1 uclari matriste var mi ──────────────────────────────────────────────
@pytest.mark.parametrize(
    "endpoint",
    [
        "GET /sablonlar",
        "POST /gorevler/sablondan",
        "POST /taslaklar/genelgeden",
        "POST /gorevler/toplu",
        "GET /belgeler",
        "POST /belgeler",
        "PATCH /belgeler/{id}",
        "GET /belgeler/celiskiler",
        "POST /gorevler/{id}/sorular",
        "GET /gorevler/{id}/sorular",
        "GET /devirler",
        "POST /devirler/{id}/cevap",
        "GET /raporlar/ozet",
        "GET /raporlar/denetim-izi",
        "GET /raporlar/icerik-boslugu",
    ],
)
def test_v1_uclari_matriste_kayitli(endpoint):
    """Matriste satırı olmayan endpoint eklenmiş sayılmaz (30-guvenlik-kvkk.md).

    Route yazılıp buraya satır eklenmezse rol_dogrula zaten 403 verir — ama sessizce,
    'yetkin yok' diyerek. Bu test o sessizliği gürültüye çevirir.
    """
    assert endpoint in ERISIM, f"{endpoint} RBAC matrisinde yok"
    assert ERISIM[endpoint], f"{endpoint} hiçbir role açık değil — kopyala-yapıştır hatası olabilir"


def test_soru_sorma_ve_gecmis_okuma_ayri_yetkiler():
    """Yetkili yönetici geçmişi OKUR ama soru SORAMAZ.

    Denetleyen ile işi yapan aynı kişi değildir; yönetici kuyruğa iş ekleyemez.
    """
    assert Rol.YETKILI_YONETICI in ERISIM["GET /gorevler/{id}/sorular"]
    assert Rol.YETKILI_YONETICI not in ERISIM["POST /gorevler/{id}/sorular"]


def test_devir_kuyrugu_yalnizca_koordinatorde():
    """Devir kuyruğu koordinatörün iş listesidir; merkez operasyon bile giremez."""
    for e in ("GET /devirler", "POST /devirler/{id}/cevap"):
        assert ERISIM[e] == frozenset({Rol.KOORDINATOR})


def test_taslak_uretimi_ve_toplu_kaydetme_yalnizca_merkezde():
    """İnsan onay kapısının iki yarısı da tek roldedir; kapı bölünmez."""
    for e in ("POST /taslaklar/genelgeden", "POST /gorevler/toplu"):
        assert ERISIM[e] == frozenset({Rol.MERKEZ_OPERASYON})
