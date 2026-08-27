"""Gorev servisi — domain ve veritabani orkestrasyonu, transaction siniri.

EN ONEMLI KURAL: her durum gecisi ve onun gorev_olayi kaydi AYNI transaction'da
yazilir. Biri yazilip digeri yazilmazsa denetim izi yalan soyler.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from sqlalchemy import ColumnElement, Select, case, func, select
from sqlalchemy.orm import Session

from app.core.config import ayarlar
from app.core.maskeleme import maskele
from app.domain.durum_makinesi import GecisIstegi, gecis_dogrula
from app.domain.enums import Durum, OlayTipi, Oncelik
from app.domain.yetki import Kimlik, YetkiHatasi, istenen_birim_dogrula, kapsam_dogrula
from app.models import Baglam, Birim, Gorev, GorevKriteri, GorevOlayi, Kullanici, RiskSkoru
from app.schemas.gorev import (
    DurumGecisiIstegi,
    GorevOlusturma,
    KriterYaniti,
    OlayYaniti,
)


class BulunamadiHatasi(Exception):
    def __init__(self, mesaj: str = "Kayit bulunamadi.") -> None:
        super().__init__(mesaj)
        self.kod = "bulunamadi"
        self.mesaj = mesaj
        self.http_kodu = 404


# Sozlesmedeki `sirala` degerleri. Varsayilan risk_desc: pano ilk bakista
# "gecikmeden once gorulmesi gerekenler" listesidir.
SIRALAMALAR = ("risk_desc", "termin_asc", "termin_desc", "oncelik_desc", "olusturma_desc")
VARSAYILAN_SIRALAMA = "risk_desc"

# Onceligi metin olarak siralamak yanlis sonuc verir ("dusuk" > "kritik").
ONCELIK_AGIRLIGI = {
    Oncelik.KRITIK.value: 4,
    Oncelik.YUKSEK.value: 3,
    Oncelik.ORTA.value: 2,
    Oncelik.DUSUK.value: 1,
}


@dataclass(frozen=True)
class GorevFiltresi:
    birim_id: int | None = None
    il: str | None = None
    durum: Durum | None = None
    oncelik: str | None = None
    baglam_id: int | None = None
    sorumlu_id: int | None = None
    riskli: bool | None = None
    termin_baslangic: date | None = None
    termin_bitis: date | None = None
    sirala: str = VARSAYILAN_SIRALAMA


# ── Sorgu kurulumu ────────────────────────────────────────────────────────
def _kapsamli_sorgu(kimlik: Kimlik, filtre: GorevFiltresi) -> Select:
    """Kapsam kisiti sorgunun WHERE'ine girer, sonuc filtrelemesine DEGIL.

    Once hepsini cekip Python'da elemek sayfalama toplamini bozar ve kacak acar.
    """
    # istenen_birim_dogrula kapsam genisletmeyi 403 ile reddeder
    birim_kisiti = istenen_birim_dogrula(kimlik, filtre.birim_id)

    # RiskSkoru HER ZAMAN tek bir outerjoin ile baglanir: hem siralama hem
    # riskli filtresi ayni join'i kullanir. Iki kez join edilirse
    # "table name risk_skoru specified more than once" hatasi alinir.
    sorgu = select(Gorev).outerjoin(RiskSkoru, RiskSkoru.gorev_id == Gorev.id)
    if birim_kisiti is not None:
        sorgu = sorgu.where(Gorev.birim_id == birim_kisiti)
    if filtre.il:
        sorgu = sorgu.join(Birim, Birim.id == Gorev.birim_id).where(Birim.il == filtre.il)
    if filtre.durum:
        sorgu = sorgu.where(Gorev.durum == filtre.durum.value)
    if filtre.oncelik:
        sorgu = sorgu.where(Gorev.oncelik == filtre.oncelik)
    if filtre.baglam_id:
        sorgu = sorgu.where(Gorev.baglam_id == filtre.baglam_id)
    if filtre.sorumlu_id:
        sorgu = sorgu.where(Gorev.sorumlu_id == filtre.sorumlu_id)
    if filtre.termin_baslangic:
        sorgu = sorgu.where(Gorev.termin >= filtre.termin_baslangic)
    if filtre.termin_bitis:
        sorgu = sorgu.where(Gorev.termin <= filtre.termin_bitis)
    if filtre.riskli:
        # Skor YALNIZCA henuz gecikmemis gorevler icindir (kriter 6.4).
        # Bayat skor satiri kalsa bile buradan sizmaz — iki katmanli savunma.
        sorgu = sorgu.where(
            RiskSkoru.skor >= ayarlar().risk_esigi,
            Gorev.durum.in_([Durum.BEKLIYOR.value, Durum.DEVAM_EDIYOR.value]),
        )
    return sorgu


def _siralama(sirala: str) -> tuple[ColumnElement, ...]:
    """Ikincil anahtar HER ZAMAN termin: esit skorda liste rastgele kaymasin."""
    if sirala == "termin_asc":
        return (Gorev.termin.asc(), Gorev.id.asc())
    if sirala == "termin_desc":
        return (Gorev.termin.desc(), Gorev.id.asc())
    if sirala == "oncelik_desc":
        return (
            case(ONCELIK_AGIRLIGI, value=Gorev.oncelik, else_=0).desc(),
            Gorev.termin.asc(),
        )
    if sirala == "olusturma_desc":
        return (Gorev.olusturma_zamani.desc(), Gorev.id.desc())
    # risk_desc — en riskli ustte, sonra en yakin termin
    return (func.coalesce(RiskSkoru.skor, 0).desc(), Gorev.termin.asc())


def gorev_listele(
    oturum: Session, kimlik: Kimlik, filtre: GorevFiltresi, atla: int, boyut: int
) -> tuple[list[Gorev], int]:
    sorgu = _kapsamli_sorgu(kimlik, filtre)
    toplam = oturum.scalar(select(func.count()).select_from(sorgu.subquery())) or 0
    kayitlar = list(
        oturum.scalars(sorgu.order_by(*_siralama(filtre.sirala)).offset(atla).limit(boyut)).unique()
    )
    return kayitlar, toplam


def gorev_getir(oturum: Session, kimlik: Kimlik, gorev_id: int) -> Gorev:
    gorev = oturum.get(Gorev, gorev_id)
    if gorev is None:
        raise BulunamadiHatasi("Gorev bulunamadi.")
    # Kapsam disi kayitta 403 doner, 404 DEGIL: sozlesme boyle diyor (kriter 2.2)
    kapsam_dogrula(kimlik, gorev.birim_id)
    return gorev


# ── Olusturma ─────────────────────────────────────────────────────────────
def gorev_olustur(oturum: Session, kimlik: Kimlik, girdi: GorevOlusturma) -> list[Gorev]:
    """Coklu il atamasi: il basina BIR gorev satiri (kriter 3.2).

    Tek satir + coklu-il alani kabul edilmez; durum makinesi il bazinda bagimsiz isler.
    """
    # Bilinmeyen baglam FK ihlaliyle 500 dondururdu; sozlesme 404 bulunamadi diyor.
    # Kontrol dongu ONCESINDE: 81 il yaziliyorsa yarisinda patlamasin.
    if oturum.get(Baglam, girdi.baglam_id) is None:
        raise BulunamadiHatasi("Baglam bulunamadi.")

    hedefler: list[tuple[int, int]] = []  # (birim_id, sorumlu_id)

    if girdi.iller:
        birimler = list(oturum.scalars(select(Birim).where(Birim.il.in_(girdi.iller))))
        bulunan = {b.il for b in birimler}
        eksik = set(girdi.iller) - bulunan
        if eksik:
            raise BulunamadiHatasi(f"Su iller tanimli degil: {', '.join(sorted(eksik))}")
        for birim in birimler:
            sorumlu = oturum.scalar(
                select(Kullanici)
                .where(Kullanici.birim_id == birim.id, Kullanici.rol == "il_sorumlusu")
                .limit(1)
            )
            if sorumlu is None:
                raise BulunamadiHatasi(f"{birim.il} icin il sorumlusu tanimli degil.")
            hedefler.append((birim.id, sorumlu.id))
    else:
        if girdi.birim_id is None or girdi.sorumlu_id is None:
            raise YetkiHatasi(
                "dogrulama_hatasi",
                "birim_id ve sorumlu_id gerekli (veya iller listesi verin).",
                422,
            )
        hedefler.append((girdi.birim_id, girdi.sorumlu_id))

    uretilenler: list[Gorev] = []
    for birim_id, sorumlu_id in hedefler:
        gorev = Gorev(
            baslik=girdi.baslik,
            aciklama=maskele(girdi.aciklama) or "",
            sorumlu_id=sorumlu_id,
            birim_id=birim_id,
            baglam_id=girdi.baglam_id,
            oncelik=girdi.oncelik.value,
            termin=girdi.termin,
            durum=Durum.BEKLIYOR.value,
            kaynak=girdi.kaynak.value,
        )
        for k in girdi.kriterler:
            gorev.kriterler.append(GorevKriteri(metin=k.metin, zorunlu=k.zorunlu))
        oturum.add(gorev)
        oturum.flush()  # id gerekli
        oturum.add(
            GorevOlayi(
                gorev_id=gorev.id,
                tip=OlayTipi.OLUSTURULDU.value,
                yeni_durum=Durum.BEKLIYOR.value,
                aciklama=f"Gorev olusturuldu ({girdi.kaynak.value}).",
                aktor_id=kimlik.kullanici_id,
            )
        )
        uretilenler.append(gorev)

    oturum.commit()
    return uretilenler


# ── Durum gecisi — tek yol ────────────────────────────────────────────────
def durum_degistir(
    oturum: Session, kimlik: Kimlik, gorev_id: int, istek: DurumGecisiIstegi
) -> Gorev:
    """Gorev durumunu degistiren TEK yol. Gecis ve olay kaydi ayni transaction'da."""
    gorev = gorev_getir(oturum, kimlik, gorev_id)

    zorunlular = [k for k in gorev.kriterler if k.zorunlu]
    kriterler_tamam = all(k.karsilandi for k in zorunlular)

    # GecisHatasi firlatirsa hicbir sey yazilmaz
    gecis_dogrula(
        GecisIstegi(
            mevcut=Durum(gorev.durum),
            yeni=istek.yeni_durum,
            aciklama=istek.aciklama,
            zorunlu_kriterler_karsilandi=kriterler_tamam,
            aktor_sistem_mi=False,  # kullanici istegi; sistem gecisi scheduler'dan gelir
        )
    )

    eski = gorev.durum
    gorev.durum = istek.yeni_durum.value
    oturum.add(
        GorevOlayi(
            gorev_id=gorev.id,
            tip=OlayTipi.DURUM_DEGISIKLIGI.value,
            eski_durum=eski,
            yeni_durum=gorev.durum,
            aciklama=maskele(istek.aciklama),
            aktor_id=kimlik.kullanici_id,
        )
    )
    oturum.commit()
    return gorev


def kriter_guncelle(
    oturum: Session,
    kimlik: Kimlik,
    gorev_id: int,
    kriter_id: int,
    karsilandi: bool,
    gerekce: str | None,
) -> GorevKriteri:
    gorev = gorev_getir(oturum, kimlik, gorev_id)
    kriter = next((k for k in gorev.kriterler if k.id == kriter_id), None)
    if kriter is None:
        raise BulunamadiHatasi("Kriter bulunamadi.")
    kriter.karsilandi = karsilandi
    kriter.gerekce = maskele(gerekce)
    oturum.add(
        GorevOlayi(
            gorev_id=gorev.id,
            tip=OlayTipi.KRITER_ISARETLENDI.value,
            aciklama=f"'{kriter.metin}' kriteri "
            f"{'karsilandi' if karsilandi else 'geri alindi'} olarak isaretlendi.",
            aktor_id=kimlik.kullanici_id,
        )
    )
    oturum.commit()
    return kriter


# ── Okuma yardimcilari ────────────────────────────────────────────────────
def olaylari_getir(oturum: Session, kimlik: Kimlik, gorev_id: int) -> list[OlayYaniti]:
    gorev_getir(oturum, kimlik, gorev_id)  # kapsam kontrolu
    satirlar = oturum.execute(
        select(GorevOlayi, Kullanici.ad)
        .outerjoin(Kullanici, Kullanici.id == GorevOlayi.aktor_id)
        .where(GorevOlayi.gorev_id == gorev_id)
        .order_by(GorevOlayi.zaman.asc(), GorevOlayi.id.asc())
    ).all()
    return [
        OlayYaniti(
            id=o.id,
            tip=o.tip,
            eski_durum=o.eski_durum,
            yeni_durum=o.yeni_durum,
            aciklama=o.aciklama,
            aktor_id=o.aktor_id,
            aktor_ad=ad or "Sistem",  # aktor_id NULL = zamanlanmis is
            zaman=o.zaman,
        )
        for o, ad in satirlar
    ]


def kriterleri_getir(oturum: Session, kimlik: Kimlik, gorev_id: int) -> list[KriterYaniti]:
    gorev = gorev_getir(oturum, kimlik, gorev_id)
    return [
        KriterYaniti(
            id=k.id, metin=k.metin, zorunlu=k.zorunlu, karsilandi=k.karsilandi, gerekce=k.gerekce
        )
        for k in sorted(gorev.kriterler, key=lambda k: k.id)
    ]


def gun_farki(termin: date, bugun: date) -> int:
    """Pozitif = termine kalan gun, negatif = gecen gun."""
    return (termin - bugun).days
