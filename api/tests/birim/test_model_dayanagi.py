"""Model ciktisinin kaynaga dayandiginin MEKANIK dogrulanmasi.

Bu testler model GEREKTIRMEZ — kontrol saf bir fonksiyon. Onemi de burada:
"uydurma yapmiyoruz" iddiasi bir sistem istemine degil, calisan bir kurala
dayaniyor ve o kural testle korunuyor.
"""

from __future__ import annotations

from app.domain.asistan import Dizin
from app.domain.asistan.dogrulama import dayanak_kontrol
from app.domain.asistan.motor import yanitla
from app.domain.enums import YanitDurumu
from tests.birim.test_asistan import ESIK, _aday  # noqa: F401  (fixture yardimcilari)

KAYNAK = (
    "Madde 5: Malzeme ve Kit Sayımı Eksik veya hasarlı malzeme tutanağı en geç "
    "48 saat içinde genel merkeze iletilmelidir."
)


def test_kaynaktaki_sayiyla_yazilan_yanit_gecer() -> None:
    sonuc = dayanak_kontrol(
        "Eksik veya hasarlı malzeme tutanağı 48 saat içinde merkeze iletilir.", KAYNAK
    )
    assert sonuc.gecti
    assert sonuc.kacak_sayilar == ()


def test_uydurulmus_SAYI_tek_basina_yaniti_reddettirir() -> None:
    """Bu alanda en tehlikeli hata uydurulmus sayidir: 48 yerine 72 diyen bir
    asistan il sorumlusuna kural ihlali yaptirir."""
    sonuc = dayanak_kontrol(
        "Eksik veya hasarlı malzeme tutanağı 72 saat içinde merkeze iletilir.", KAYNAK
    )
    assert not sonuc.gecti
    assert "72" in sonuc.kacak_sayilar
    assert "72" in sonuc.sebep


def test_kaynakta_olmayan_cumle_eklenirse_dayanak_orani_duser() -> None:
    sonuc = dayanak_kontrol(
        "Tutanak 48 saat içinde iletilir. Gecikme hâlinde eğitmene disiplin "
        "cezası uygulanır ve ödeme kesintisi yapılır.",
        KAYNAK,
    )
    assert not sonuc.gecti
    assert sonuc.oran < 0.75


def test_bos_model_ciktisi_gecmez() -> None:
    assert not dayanak_kontrol("", KAYNAK).gecti


# ── Motor entegrasyonu: model sahte bir geri cagirimla taklit edilir ─────────


def _dizin() -> Dizin:
    from app.domain.asistan.getirme import Aday

    return Dizin(
        [
            Aday(
                parca_id=1,
                belge_id=1,
                belge_adi="Yönerge",
                surum="2.0",
                baslik="BÖLÜM 3",
                madde_no="Madde 5",
                sayfa=3,
                metin=KAYNAK,
            )
        ]
    )


def test_dayanakli_model_ciktisi_kullanilir() -> None:
    dizin = _dizin()
    sonuc = yanitla(
        dizin,
        "Hasarlı malzeme tutanağı kaç saat içinde iletilir?",
        esik=ESIK,
        yeniden_ifade=lambda _s, _k: "Hasarlı malzeme tutanağı 48 saat içinde merkeze iletilir.",
    )
    assert sonuc.durum is YanitDurumu.YANITLANDI
    assert sonuc.uretim_yolu == "model"
    assert sonuc.metin.startswith("Hasarlı malzeme tutanağı 48 saat")


def test_uydurma_model_ciktisi_ATILIR_kaynak_cumlesi_doner() -> None:
    """Model yalnizca IYILESTIREBILIR; bozamaz."""
    dizin = _dizin()
    sonuc = yanitla(
        dizin,
        "Hasarlı malzeme tutanağı kaç saat içinde iletilir?",
        esik=ESIK,
        yeniden_ifade=lambda _s, _k: "Tutanak 72 saat içinde iletilir ve ceza kesilir.",
    )
    assert sonuc.uretim_yolu == "alinti"
    assert sonuc.metin == KAYNAK
    assert "72" not in sonuc.metin


def test_model_yoksa_urun_calismaya_devam_eder() -> None:
    """Model ucu kapaliysa geri cagirim None doner; yanit yine uretilir."""
    sonuc = yanitla(
        _dizin(),
        "Hasarlı malzeme tutanağı kaç saat içinde iletilir?",
        esik=ESIK,
        yeniden_ifade=lambda _s, _k: None,
    )
    assert sonuc.durum is YanitDurumu.YANITLANDI
    assert sonuc.uretim_yolu == "alinti"


def test_model_devir_kararini_DEGISTIREMEZ() -> None:
    """Devir karari model cagrilmadan once verilir. Model bir sey uretse bile
    esik altindaki soru yanitlanmaz."""
    sonuc = yanitla(
        _dizin(),
        "Atölye klima bakımı hangi bütçeden ödenir?",
        esik=ESIK,
        yeniden_ifade=lambda _s, _k: "Klima bakımı genel bütçeden ödenir.",
    )
    assert sonuc.durum is YanitDurumu.DEVREDILDI
    assert sonuc.metin == ""
