"""Risk skoru hesabı ve gerekçe üretimi — TDD zorunlu alan (c).

Kabul kriteri 6.4: "henüz gecikmemiş ama riskli görevler ayrı işaretli ve
gerekçesi okunabilir cümle olarak yazılı."

Bu dosyadaki en önemli test `test_her_kural_gerekce_uretir` — sözleşmeyi
gelecekteki kurallar için de zorlar.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date

import pytest

from app.domain.enums import Durum, Oncelik
from app.domain.risk.kurallar import KURALLAR, KuralSonucu, RiskGirdisi
from app.domain.risk.motor import skor_hesapla

BUGUN = date(2026, 8, 26)


def girdi(**degisiklik) -> RiskGirdisi:
    varsayilan = dict(
        durum=Durum.BEKLIYOR,
        termin=date(2026, 9, 30),          # uzak termin
        oncelik=Oncelik.ORTA,
        simdi=BUGUN,
        birim_gecmis_gecikme_orani=0.0,
        birim_gecmis_gorev_sayisi=40,
        sorumlu_acik_gorev_sayisi=3,
    )
    varsayilan.update(degisiklik)
    return RiskGirdisi(**varsayilan)


def riskli_girdi() -> RiskGirdisi:
    return girdi(
        termin=date(2026, 8, 29),          # T-3
        birim_gecmis_gecikme_orani=0.60,
        sorumlu_acik_gorev_sayisi=14,
        oncelik=Oncelik.KRITIK,
    )


# ══════════════════════════════════════════════════════════════════════════
# SÖZLEŞME: her kural, puan üretiyorsa gerekçe cümlesi parçası üretmek ZORUNDA
# ══════════════════════════════════════════════════════════════════════════
def test_kural_listesi_bos_degil():
    assert len(KURALLAR) >= 4


@pytest.mark.parametrize("kural", KURALLAR, ids=lambda k: k.__name__)
def test_her_kural_gerekce_uretir(kural):
    """Gerekçe üretmeyen kural motora kaydedilmez. Sözleşme budur."""
    sonuc = kural(riskli_girdi())
    assert isinstance(sonuc, KuralSonucu)
    if sonuc.puan > 0:
        assert sonuc.gerekce, f"{kural.__name__} puan üretti ama gerekçe vermedi"


@pytest.mark.parametrize("kural", KURALLAR, ids=lambda k: k.__name__)
def test_gerekce_sayi_icerir(kural):
    """Ölçtüğün şeyi söyle: kaç gün, kaç görev, yüzde kaç."""
    sonuc = kural(riskli_girdi())
    if sonuc.puan > 0:
        assert any(k.isdigit() for k in sonuc.gerekce), (
            f"{kural.__name__} gerekçesinde sayı yok: {sonuc.gerekce!r}"
        )


@pytest.mark.parametrize("kural", KURALLAR, ids=lambda k: k.__name__)
def test_gerekce_cumleye_yerlesecek_bicimde(kural):
    """Motor cümleye yerleştirir: küçük harfle başlar, nokta ile bitmez."""
    sonuc = kural(riskli_girdi())
    if sonuc.puan > 0:
        assert not sonuc.gerekce.endswith("."), sonuc.gerekce
        assert sonuc.gerekce[0].islower(), sonuc.gerekce


@pytest.mark.parametrize("kural", KURALLAR, ids=lambda k: k.__name__)
def test_temiz_girdide_kural_tetiklenmez(kural):
    sonuc = kural(girdi())
    assert sonuc.puan == 0
    assert sonuc.gerekce is None


@pytest.mark.parametrize("kural", KURALLAR, ids=lambda k: k.__name__)
def test_kural_saf_fonksiyon(kural):
    """Aynı girdi aynı sonucu vermeli — içeride datetime.now() olamaz."""
    g = riskli_girdi()
    assert kural(g) == kural(g)


# ══════════════════════════════════════════════════════════════════════════
# Tek tek kurallar
# ══════════════════════════════════════════════════════════════════════════
def test_gecmis_gecikme_kurali_tetiklenir():
    from app.domain.risk.kurallar import gecmis_gecikme

    sonuc = gecmis_gecikme(girdi(birim_gecmis_gecikme_orani=0.60))
    assert sonuc.puan > 0
    assert "%" in sonuc.gerekce


def test_gecmis_gecikme_yetersiz_gecmiste_tetiklenmez():
    """Üç görevlik geçmişten oran çıkarmak istatistik değil, gürültü."""
    from app.domain.risk.kurallar import gecmis_gecikme

    assert gecmis_gecikme(girdi(birim_gecmis_gecikme_orani=1.0,
                                birim_gecmis_gorev_sayisi=2)).puan == 0


def test_sorumlu_yuku_kurali_tetiklenir():
    from app.domain.risk.kurallar import sorumlu_yuku

    sonuc = sorumlu_yuku(girdi(sorumlu_acik_gorev_sayisi=14))
    assert sonuc.puan > 0
    assert "14" in sonuc.gerekce


def test_durum_hareketsizligi_termine_yakin_bekliyorda_tetiklenir():
    from app.domain.risk.kurallar import durum_hareketsizligi

    sonuc = durum_hareketsizligi(girdi(durum=Durum.BEKLIYOR, termin=date(2026, 8, 29)))
    assert sonuc.puan > 0


def test_durum_hareketsizligi_devam_ediyorsa_tetiklenmez():
    from app.domain.risk.kurallar import durum_hareketsizligi

    assert durum_hareketsizligi(
        girdi(durum=Durum.DEVAM_EDIYOR, termin=date(2026, 8, 29))
    ).puan == 0


def test_termin_yakinligi_onemli_ve_yakin_gorevde_tetiklenir():
    """Öncelik tek başına kural değil, ağırlıktır: 'önceliği kritik' sayı taşımayan
    zayıf bir gerekçedir. Anlamlı olan, önemli bir işin terminine ne kaldığıdır."""
    from app.domain.risk.kurallar import termin_yakinligi

    yakin = date(2026, 8, 29)  # T-3
    assert termin_yakinligi(girdi(oncelik=Oncelik.KRITIK, termin=yakin)).puan > 0
    assert termin_yakinligi(girdi(oncelik=Oncelik.DUSUK, termin=yakin)).puan == 0
    assert termin_yakinligi(girdi(oncelik=Oncelik.KRITIK)).puan == 0  # termin uzak


# ══════════════════════════════════════════════════════════════════════════
# Motor
# ══════════════════════════════════════════════════════════════════════════
def test_riskli_gorevde_skor_ve_okunabilir_cumle():
    sonuc = skor_hesapla(riskli_girdi(), esik=40)
    assert sonuc.skor > 40
    assert sonuc.riskli_mi
    assert sonuc.gerekce_metni.startswith("Bu görev riskli çünkü ")
    assert sonuc.gerekce_metni.endswith(".")
    assert " ve " in sonuc.gerekce_metni, "birden fazla parça 've' ile birleşmeli"


def test_temiz_gorevde_skor_sifir_ve_gerekce_yine_de_cumle():
    sonuc = skor_hesapla(girdi(), esik=40)
    assert sonuc.skor == 0
    assert not sonuc.riskli_mi
    assert sonuc.gerekce_metni  # bos birakilmaz
    assert sonuc.gerekce_metni.endswith(".")


def test_gerekce_asla_bos_donmez():
    """Kara kutu skor kabul edilmez — her skorun yanında cümle olur."""
    for g in (girdi(), riskli_girdi(), girdi(sorumlu_acik_gorev_sayisi=14)):
        assert skor_hesapla(g, esik=40).gerekce_metni.strip()


def test_tek_parcada_ve_kullanilmaz():
    sonuc = skor_hesapla(girdi(sorumlu_acik_gorev_sayisi=14), esik=40)
    assert " ve " not in sonuc.gerekce_metni


# ── 6.4 · Skor yalnızca henüz gecikmemiş görevler için ────────────────────
@pytest.mark.parametrize("durum", [Durum.GECIKTI, Durum.TAMAMLANDI])
def test_gecikmis_veya_kapanmis_gorev_skorlanmaz(durum):
    """Gecikmiş görev zaten gecikti; tahmine ihtiyacı yok."""
    sonuc = skor_hesapla(replace(riskli_girdi(), durum=durum), esik=40)
    assert sonuc.skor == 0
    assert not sonuc.riskli_mi


def test_esik_disaridan_gelir():
    g = riskli_girdi()
    assert skor_hesapla(g, esik=10).riskli_mi
    assert not skor_hesapla(g, esik=999).riskli_mi


def test_skor_ust_sinirda_kirpilir():
    sonuc = skor_hesapla(riskli_girdi(), esik=40)
    assert 0 <= sonuc.skor <= 100
