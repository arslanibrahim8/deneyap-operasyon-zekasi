"""Yanit vermeme ve devir politikasi — V1'in en guclu iddiasi.

Bu modul sqlalchemy ve fastapi import etmez.

Kural: guven esigin altindaysa METIN URETILMEZ. Bos string doner, durum
'devredildi' olur, soru koordinator kuyruguna dusar. "Muhtemelen soyledir"
diyen bir asistan, il sorumlusunu yanlis islem yapmaya ikna eder; sessiz kalan
asistan yalnizca bir insanin zamanini alir. Ikisi ayni maliyet degil.

YANIT METNI URETILMEZ, ALINTILANIR. Esik asildiginda donen metin, kaynak
parcanin KENDI cumlesidir. Yeniden yazan bir model yok; dolayisiyla yanitin
kaynaktan sapmasi mumkun degil. Bir model ortami baglandiginda burasi
"alintiyi yeniden ifade et, atiflari koru" adimiyla degistirilir — sozlesme
(AsistanSonucu) ayni kalir.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from app.domain.asistan.celiski import celiskileri_bul
from app.domain.asistan.dogrulama import dayanak_kontrol
from app.domain.asistan.getirme import Bulgu, Dizin
from app.domain.enums import YanitDurumu

# (soru, kaynak_metni) -> yeniden ifade edilmis yanit veya None.
# Model istemcisi BU KATMANA import edilmez; servis katmani gecirir.
YenidenIfade = Callable[[str, str], str | None]

# Ikincil bar: en iyi bulgunun bu kadar altina dusen parca atif olarak eklenmez.
_ATIF_ORANI = 0.75


@dataclass(frozen=True)
class Atif:
    parca_id: int
    belge_adi: str
    surum: str
    madde_no: str | None
    sayfa: int | None


@dataclass(frozen=True)
class AsistanSonucu:
    durum: YanitDurumu
    metin: str
    guven: float
    atiflar: tuple[Atif, ...]
    devir_gerekcesi: str | None = None
    celiski_uyarisi: str | None = None
    # "alinti" = kaynagin kendi cumlesi · "model" = model yeniden ifade etti
    # ve dayanak kontrolunden gecti. Arayuz bunu rozetle gosterir; kullanici
    # cumlenin nereden geldigini bilmeden guvenemez.
    uretim_yolu: str = "alinti"
    dayanak_orani: float | None = None


def _devir_gerekcesi(dizin: Dizin, soru: str, bulgular: list[Bulgu], esik: float) -> str:
    """Neden cevaplanamadigini INSANIN anlayacagi bicimde soyler.

    "Yeterli guvenilirlikte dogrulanamadi" tek basina bir sey anlatmaz; koordinator
    kuyrukta neyi cevaplayacagini bilmeli.
    """
    bilinmeyen = dizin.bilinmeyen_terimler(soru)
    if bilinmeyen:
        liste = ", ".join(f"“{t}”" for t in bilinmeyen[:4])
        return (
            f"{liste} terimi doğrulanmış kaynak havuzunda hiç geçmiyor; "
            f"bu soruyu karşılayan bir madde yok."
        )
    if bulgular:
        en_iyi = bulgular[0]
        return (
            f"En yakın kaynak ({en_iyi.aday.madde_no or en_iyi.aday.baslik}) "
            f"soruyla %{en_iyi.skor * 100:.0f} örtüştü; eşik %{esik * 100:.0f}. "
            f"Kısmi eşleşmeyle cevap üretilmedi."
        )
    return "Soru, kaynak havuzundaki hiçbir maddeyle eşleşmedi."


def yanitla(
    dizin: Dizin,
    soru: str,
    *,
    esik: float,
    yeniden_ifade: YenidenIfade | None = None,
) -> AsistanSonucu:
    """Sorudan yanit veya devir uretir. Aradaki karar TEK yerde: burasi.

    `yeniden_ifade` verilirse (yerel dil modeli bagliysa) getirilen parca daha
    okunakli bir cevaba donusturulur — AMA once dayanak kontrolunden gecer.
    Kontrolu gecemezse model ciktisi ATILIR ve kaynagin kendi cumlesi doner.
    Model bu yolda yalnizca iyilestirebilir; devir kararini ve atiflari
    DEGISTIREMEZ, cunku ikisi de model cagrilmadan once belirlenir.
    """
    bulgular = dizin.ara(soru)
    en_iyi = bulgular[0] if bulgular else None

    if en_iyi is None or en_iyi.skor < esik:
        return AsistanSonucu(
            durum=YanitDurumu.DEVREDILDI,
            metin="",  # kaynaksiz tek cumle uretilmez
            guven=round(en_iyi.skor, 2) if en_iyi else 0.0,
            atiflar=(),
            devir_gerekcesi=_devir_gerekcesi(dizin, soru, bulgular, esik),
        )

    kabul = [b for b in bulgular if b.skor >= en_iyi.skor * _ATIF_ORANI]
    atiflar = tuple(
        Atif(
            parca_id=b.aday.parca_id,
            belge_adi=b.aday.belge_adi,
            surum=b.aday.surum,
            madde_no=b.aday.madde_no,
            sayfa=b.aday.sayfa,
        )
        for b in kabul
    )

    kaynak_metni = en_iyi.aday.metin
    metin, yol, dayanak = kaynak_metni, "alinti", None

    if yeniden_ifade is not None:
        aday = yeniden_ifade(soru, kaynak_metni)
        if aday:
            kontrol = dayanak_kontrol(aday, kaynak_metni)
            dayanak = kontrol.oran
            if kontrol.gecti:
                metin, yol = aday, "model"
            # Gecemezse sessizce alintiya doneriz: uydurma sayi iceren bir
            # cumleyi gostermektense kaynagin kendi cumlesini gostermek yeglenir.

    celiskiler = celiskileri_bul([b.aday for b in kabul])
    return AsistanSonucu(
        durum=YanitDurumu.YANITLANDI,
        metin=metin,
        guven=round(en_iyi.skor, 2),
        atiflar=atiflar,
        celiski_uyarisi=celiskiler[0].uyari if celiskiler else None,
        uretim_yolu=yol,
        dayanak_orani=dayanak,
    )
