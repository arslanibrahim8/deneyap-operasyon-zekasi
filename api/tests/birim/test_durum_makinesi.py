"""Durum makinesi geçiş kuralları — TDD zorunlu alan (a).

Kabul kriterleri 5.1–5.4 ve 6.1'in "kullanıcı işaretlemesiyle değil" kısmı.
DB yok, HTTP yok, mock yok.
"""

from __future__ import annotations

import pytest

from app.domain.durum_makinesi import GecisHatasi, GecisIstegi, gecis_dogrula
from app.domain.enums import Durum


def istek(
    mevcut: Durum,
    yeni: Durum,
    *,
    aciklama: str | None = "gecerli bir aciklama",
    kriterler_tamam: bool = True,
    sistem: bool = False,
) -> GecisIstegi:
    return GecisIstegi(
        mevcut=mevcut,
        yeni=yeni,
        aciklama=aciklama,
        zorunlu_kriterler_karsilandi=kriterler_tamam,
        aktor_sistem_mi=sistem,
    )


# ── 5.1 · Tam dört durum ──────────────────────────────────────────────────
def test_tam_dort_durum_var():
    assert [d.value for d in Durum] == ["bekliyor", "devam_ediyor", "tamamlandi", "gecikti"]


# ── 5.2 · Geçerli geçişler ────────────────────────────────────────────────
@pytest.mark.parametrize(
    "mevcut,yeni",
    [
        (Durum.BEKLIYOR, Durum.DEVAM_EDIYOR),
        (Durum.DEVAM_EDIYOR, Durum.TAMAMLANDI),
        (Durum.GECIKTI, Durum.DEVAM_EDIYOR),
        (Durum.GECIKTI, Durum.TAMAMLANDI),
    ],
)
def test_gecerli_gecisler_kabul_edilir(mevcut, yeni):
    gecis_dogrula(istek(mevcut, yeni))


def test_tamamlandidan_bekliyora_donulemez():
    with pytest.raises(GecisHatasi) as h:
        gecis_dogrula(istek(Durum.TAMAMLANDI, Durum.BEKLIYOR))
    assert h.value.kod == "gecersiz_gecis"


def test_tamamlandi_terminaldir():
    for hedef in (Durum.BEKLIYOR, Durum.DEVAM_EDIYOR, Durum.GECIKTI):
        with pytest.raises(GecisHatasi):
            gecis_dogrula(istek(Durum.TAMAMLANDI, hedef))


def test_bekliyordan_dogrudan_tamamlandiya_gecilemez():
    with pytest.raises(GecisHatasi) as h:
        gecis_dogrula(istek(Durum.BEKLIYOR, Durum.TAMAMLANDI))
    assert h.value.kod == "gecersiz_gecis"


def test_ayni_duruma_gecis_reddedilir():
    with pytest.raises(GecisHatasi):
        gecis_dogrula(istek(Durum.DEVAM_EDIYOR, Durum.DEVAM_EDIYOR))


# ── 6.1 · Gecikti yalnızca zamanlanmış iş tarafından yazılır ──────────────
@pytest.mark.parametrize("mevcut", [Durum.BEKLIYOR, Durum.DEVAM_EDIYOR])
def test_kullanici_gecikti_yazamaz(mevcut):
    with pytest.raises(GecisHatasi) as h:
        gecis_dogrula(istek(mevcut, Durum.GECIKTI, sistem=False))
    assert h.value.kod == "gecersiz_gecis"


@pytest.mark.parametrize("mevcut", [Durum.BEKLIYOR, Durum.DEVAM_EDIYOR])
def test_sistem_gecikti_yazabilir(mevcut):
    gecis_dogrula(istek(mevcut, Durum.GECIKTI, aciklama=None, sistem=True))


def test_tamamlanmis_gorev_gecikemez():
    with pytest.raises(GecisHatasi):
        gecis_dogrula(istek(Durum.TAMAMLANDI, Durum.GECIKTI, sistem=True))


# ── 5.3 · Açıklama zorunluluğu ────────────────────────────────────────────
@pytest.mark.parametrize("hedef", [Durum.DEVAM_EDIYOR, Durum.TAMAMLANDI])
@pytest.mark.parametrize("bos", [None, "", "   ", "\n\t "])
def test_aciklama_zorunlu(hedef, bos):
    kaynak = Durum.BEKLIYOR if hedef is Durum.DEVAM_EDIYOR else Durum.DEVAM_EDIYOR
    with pytest.raises(GecisHatasi) as h:
        gecis_dogrula(istek(kaynak, hedef, aciklama=bos))
    assert h.value.kod == "dogrulama_hatasi"


def test_sistem_gecisinde_aciklama_istenmez():
    gecis_dogrula(istek(Durum.BEKLIYOR, Durum.GECIKTI, aciklama=None, sistem=True))


# ── 5.4 · Kapanış kalite kapısı ───────────────────────────────────────────
def test_zorunlu_kriter_karsilanmadan_tamamlanamaz():
    with pytest.raises(GecisHatasi) as h:
        gecis_dogrula(istek(Durum.DEVAM_EDIYOR, Durum.TAMAMLANDI, kriterler_tamam=False))
    assert h.value.kod == "kriter_karsilanmadi"


def test_kriterler_karsilandiktan_sonra_tamamlanir():
    gecis_dogrula(istek(Durum.DEVAM_EDIYOR, Durum.TAMAMLANDI, kriterler_tamam=True))


def test_kalite_kapisi_yalnizca_tamamlandi_icin():
    # devam_ediyor'a gecerken kriter aranmaz
    gecis_dogrula(istek(Durum.BEKLIYOR, Durum.DEVAM_EDIYOR, kriterler_tamam=False))


# ── Hata sırası: once gecerlilik, sonra aciklama, sonra kriter ────────────
def test_gecersiz_gecis_aciklama_hatasindan_once_bildirilir():
    with pytest.raises(GecisHatasi) as h:
        gecis_dogrula(istek(Durum.TAMAMLANDI, Durum.DEVAM_EDIYOR, aciklama=None))
    assert h.value.kod == "gecersiz_gecis"


def test_aciklama_hatasi_kriter_hatasindan_once_bildirilir():
    with pytest.raises(GecisHatasi) as h:
        gecis_dogrula(
            istek(Durum.DEVAM_EDIYOR, Durum.TAMAMLANDI, aciklama=None, kriterler_tamam=False)
        )
    assert h.value.kod == "dogrulama_hatasi"
