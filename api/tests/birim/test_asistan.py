"""Asistan cekirdegi — yanit vermeme politikasi ve atif zorunlulugu.

DB yok, HTTP yok, model yok. Urunun "kaynaksiz cumle uretmez" iddiasinin
dayanagi burasi; iddianin testi de burada durur.
"""

from __future__ import annotations

import pytest

from app.domain.asistan import Aday, Dizin, bolumle, celiskileri_bul
from app.domain.asistan.metin import govdele, kucult, terimler
from app.domain.asistan.motor import yanitla
from app.domain.enums import YanitDurumu

ESIK = 0.45


def _aday(
    pid: int,
    metin: str,
    *,
    belge: str = "Kılavuz",
    surum: str = "1.0",
    madde: str | None = None,
    sayfa: int = 1,
) -> Aday:
    return Aday(
        parca_id=pid,
        belge_id=1,
        belge_adi=belge,
        surum=surum,
        baslik="BÖLÜM 1",
        madde_no=madde,
        sayfa=sayfa,
        metin=metin,
    )


@pytest.fixture
def dizin() -> Dizin:
    return Dizin(
        [
            _aday(
                1,
                "Madde 3: Öğrenci Devamsızlık Takibi Öğrencilerin toplam modül "
                "süresinin %20'sinden fazlasına devamsızlık yapması durumunda ilişiği "
                "kesilir.",
                madde="Madde 3",
                sayfa=2,
            ),
            _aday(
                2,
                "Madde 4.2: Eğitmen Yoklama Girişi Eğitmenler ders yoklama formlarını "
                "ilgili haftayı takip eden ilk iş günü saat 17:00'ye kadar sisteme "
                "girmek zorundadır.",
                madde="Madde 4.2",
                sayfa=3,
            ),
            _aday(
                3,
                "Madde 5: Malzeme ve Kit Sayımı Eksik veya hasarlı malzeme tutanağı "
                "en geç 48 saat içinde genel merkeze iletilmelidir.",
                madde="Madde 5",
                sayfa=3,
            ),
        ]
    )


# ── Turkce metin isleme ──────────────────────────────────────────────────────


def test_kucultme_turkce_I_harfini_dogru_cevirir() -> None:
    # Python'un varsayilan lower()'i "IL" -> "il" yapar ama "İL" -> "i̇l" uretir.
    assert kucult("İL SORUMLUSU") == "il sorumlusu"
    assert kucult("KIT SAYIMI") == "kıt sayımı"


@pytest.mark.parametrize(
    ("kelime", "beklenen"),
    [
        ("yoklamalarını", "yokla"),
        ("yoklama", "yokla"),
        ("sınırı", "sınır"),
        ("devamsızlık", "devam"),
    ],
)
def test_govdeleme_ayni_koku_ayni_kovaya_atar(kelime: str, beklenen: str) -> None:
    assert govdele(kelime) == beklenen


def test_durak_kelimeler_govdeleme_sonrasi_da_elenir() -> None:
    # "kaçtır" -> "kaç": soru kelimesidir, terim sayilmamali.
    assert "kaç" not in terimler("Devamsızlık sınırı yüzde kaçtır?")


def test_yuzde_isareti_ile_yuzde_kelimesi_ayni_terime_duser() -> None:
    # Soruda "yüzde 20", belgede "%20" yaziyor; ayni sey.
    assert "20" in terimler("%20")


# ── Yanit vermeme politikasi ─────────────────────────────────────────────────


def test_kaynakta_olan_soru_atifla_yanitlanir(dizin: Dizin) -> None:
    sonuc = yanitla(dizin, "Eğitmenler yoklama formlarını ne zaman girer?", esik=ESIK)

    assert sonuc.durum is YanitDurumu.YANITLANDI
    assert sonuc.atiflar, "yanitlanan soruda atif zorunlu"
    assert sonuc.atiflar[0].madde_no == "Madde 4.2"
    assert sonuc.metin, "yanitlandi ise metin bos olamaz"


def test_kaynakta_olmayan_soru_devredilir_ve_metin_URETILMEZ(dizin: Dizin) -> None:
    sonuc = yanitla(dizin, "Atölye klima bakımı hangi bütçeden ödenir?", esik=ESIK)

    assert sonuc.durum is YanitDurumu.DEVREDILDI
    assert sonuc.metin == "", "kaynaksiz tek cumle uretilmez"
    assert sonuc.atiflar == ()


def test_devir_gerekcesi_hangi_terimin_kaynaksiz_oldugunu_soyler(dizin: Dizin) -> None:
    # Koordinator kuyrukta neyi cevaplayacagini bilmeli; "guvenilir degil" yetmez.
    sonuc = yanitla(dizin, "Eğitmene kaç TL para cezası kesilir?", esik=ESIK)

    assert sonuc.durum is YanitDurumu.DEVREDILDI
    assert sonuc.devir_gerekcesi is not None
    assert "ceza" in sonuc.devir_gerekcesi


def test_sabit_tuzak_listesi_YOK_yeni_tuzak_da_devredilir(dizin: Dizin) -> None:
    """Devralinan surumde tuzak savunmasi sabit kelime listesineydi; listede
    olmayan tuzaklarda uydurma uretiyordu. Bu test o gerilemeyi yakalar."""
    for soru in (
        "Eğitmenlere dağıtılacak tişörtlerin beden tablosu nedir?",
        "Atölye kit dolabının anahtarı hangi personelde bulunur?",
        "Yedek eğitmen asil eğitmenden kaç TL az ücret alır?",
    ):
        assert yanitla(dizin, soru, esik=ESIK).durum is YanitDurumu.DEVREDILDI, soru


def test_bos_soru_devredilir(dizin: Dizin) -> None:
    assert yanitla(dizin, "?????", esik=ESIK).durum is YanitDurumu.DEVREDILDI


def test_guven_esigi_yukseldikce_devir_artar(dizin: Dizin) -> None:
    soru = "Malzeme tutanağı kaç saat içinde merkeze iletilir?"
    assert yanitla(dizin, soru, esik=0.30).durum is YanitDurumu.YANITLANDI
    assert yanitla(dizin, soru, esik=0.99).durum is YanitDurumu.DEVREDILDI


def test_dagarcik_disi_terim_guveni_dusurur(dizin: Dizin) -> None:
    tanidik = dizin.dagarcik_orani("Yoklama formu ne zaman girilir?")
    yabanci = dizin.dagarcik_orani("Yoklama formu için kaç TL ceza kesilir?")
    assert yabanci < tanidik


# ── Surum celiskisi ──────────────────────────────────────────────────────────


def test_ayni_belgenin_iki_surumu_celiski_uretir() -> None:
    eski = _aday(
        1,
        "Madde 3: Öğrenci Devamsızlık Takibi Öğrencilerin modül süresinin "
        "%25'inden fazlasına devamsızlık yapması durumunda ilişiği kesilir.",
        belge="Yönerge",
        surum="1.0",
        madde="Madde 3",
    )
    yeni = _aday(
        2,
        "Madde 3: Öğrenci Devamsızlık Takibi Öğrencilerin modül süresinin "
        "%20'sinden fazlasına devamsızlık yapması durumunda ilişiği kesilir.",
        belge="Yönerge",
        surum="2.0",
        madde="Madde 3",
    )

    celiskiler = celiskileri_bul([eski, yeni])

    assert celiskiler, "ayni konuda %25 ve %20 celiskidir"
    assert {celiskiler[0].deger_a, celiskiler[0].deger_b} == {20, 25}
    assert "Geçerlilik tarihi" in celiskiler[0].uyari


def test_ayni_belgenin_ayni_surumu_kendisiyle_celismez() -> None:
    a = _aday(1, "Rapor 3 gün içinde iletilir.", belge="Kılavuz", surum="1.0")
    b = _aday(2, "Tutanak 5 gün içinde iletilir.", belge="Kılavuz", surum="1.0")
    assert celiskileri_bul([a, b]) == []


def test_ayni_buyuklugun_iki_yazimi_celiski_sayilmaz() -> None:
    # 48 saat = 2 gun. Farkli birim, ayni kural.
    a = _aday(1, "Hasar tutanağı 48 saat içinde iletilir.", belge="A", surum="1.0")
    b = _aday(2, "Hasar tutanağı 2 gün içinde iletilir.", belge="B", surum="1.0")
    assert celiskileri_bul([a, b]) == []


# ── Bolumleme ────────────────────────────────────────────────────────────────


def test_bolumleme_madde_ve_sayfayi_yakalar() -> None:
    parcalar = bolumle(
        "[SAYFA 1]\n"
        "BÖLÜM 1: GENEL ESASLAR\n"
        "Madde 1: Amaç\nBu yönerge kapsamı belirler.\n"
        "[SAYFA 2]\n"
        "Madde 2: Görevlendirme\nAtamalar 10 gün önce tamamlanır.\n"
    )

    assert [p.madde_no for p in parcalar] == ["Madde 1", "Madde 2"]
    assert [p.sayfa for p in parcalar] == [1, 2]
    assert parcalar[0].baslik == "BÖLÜM 1: GENEL ESASLAR"


def test_bolumleme_atif_icin_madde_numarasini_korur() -> None:
    # Sabit karakter penceresiyle kesseydik atif "karakter 1200-1800" olurdu
    # ve kimse dogrulayamazdi.
    parcalar = bolumle("Madde 4.2: Yoklama\nHafta içi girilir.")
    assert parcalar[0].madde_no == "Madde 4.2"
