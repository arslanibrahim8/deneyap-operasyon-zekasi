"""Gorev endpoint'leri — madde 3, 4, 5, 6.

Route yalnizca uc sey yapar: sema dogrular, servis cagirir, yanit dondurur.
Is kurali burada durmaz.
"""

from __future__ import annotations

from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.api.deps import Oturum, SayfalamaBagi, yetki
from app.domain.enums import Durum, Oncelik
from app.domain.yetki import Kimlik
from app.models import Kullanici
from app.schemas.gorev import (
    DurumGecisiIstegi,
    GorevDetayi,
    GorevGuncelleme,
    GorevOlusturma,
    GorevOzeti,
    KriterGuncelleme,
    KriterYaniti,
    OlayYaniti,
    RiskKarariIstegi,
    RiskYaniti,
    SablondanGorev,
)
from app.schemas.ortak import Sayfa
from app.services import gorev_servisi, risk_servisi, sablon_servisi, sunum

yonlendirici = APIRouter(prefix="/gorevler", tags=["gorevler"])


@yonlendirici.get("", response_model=Sayfa[GorevOzeti], summary="Gorevleri listele")
def listele(
    oturum: Oturum,
    sayfalama: SayfalamaBagi,
    birim_id: Annotated[int | None, Query()] = None,
    il: Annotated[str | None, Query()] = None,
    durum: Annotated[Durum | None, Query()] = None,
    oncelik: Annotated[Oncelik | None, Query()] = None,
    baglam_id: Annotated[int | None, Query()] = None,
    sorumlu_id: Annotated[int | None, Query()] = None,
    riskli: Annotated[bool | None, Query()] = None,
    termin_baslangic: Annotated[date | None, Query()] = None,
    termin_bitis: Annotated[date | None, Query()] = None,
    sirala: Annotated[
        str, Query(pattern="^(risk_desc|termin_asc|termin_desc|oncelik_desc|olusturma_desc)$")
    ] = gorev_servisi.VARSAYILAN_SIRALAMA,
    kimlik: Kimlik = Depends(yetki("GET /gorevler")),
) -> Sayfa[GorevOzeti]:
    """Kapsam filtresi SUNUCUDA uygulanir. birim_id bir daraltmadir, genisletme degil.

    Gecersiz `sirala` degeri 422 doner, sessizce varsayilana dusmez.
    """
    filtre = gorev_servisi.GorevFiltresi(
        birim_id=birim_id,
        il=il,
        durum=durum,
        oncelik=oncelik.value if oncelik else None,
        baglam_id=baglam_id,
        sorumlu_id=sorumlu_id,
        riskli=riskli,
        termin_baslangic=termin_baslangic,
        termin_bitis=termin_bitis,
        sirala=sirala,
    )
    kayitlar, toplam = gorev_servisi.gorev_listele(
        oturum, kimlik, filtre, sayfalama.atla, sayfalama.boyut
    )
    return Sayfa(
        veriler=sunum.gorev_ozetleri(oturum, kayitlar, date.today()),
        sayfa=sayfalama.sayfa,
        boyut=sayfalama.boyut,
        toplam=toplam,
    )


@yonlendirici.post("", response_model=Sayfa[GorevOzeti], status_code=201, summary="Gorev olustur")
def olustur(
    istek: GorevOlusturma,
    oturum: Oturum,
    kimlik: Kimlik = Depends(yetki("POST /gorevler")),
) -> Sayfa[GorevOzeti]:
    """`iller` verilirse il basina bir gorev satiri uretir (81 il senaryosu)."""
    uretilenler = gorev_servisi.gorev_olustur(oturum, kimlik, istek)
    ozetler = sunum.gorev_ozetleri(oturum, uretilenler, date.today())
    return Sayfa(veriler=ozetler, sayfa=1, boyut=len(ozetler), toplam=len(ozetler))


@yonlendirici.post(
    "/sablondan", response_model=Sayfa[GorevOzeti], status_code=201, summary="Sablondan gorev"
)
def sablondan(
    istek: SablondanGorev,
    oturum: Oturum,
    kimlik: Kimlik = Depends(yetki("POST /gorevler/sablondan")),
) -> Sayfa[GorevOzeti]:
    """Uretilen gorev sablonun kriterlerini ve varsayilan suresini devralir (kriter 3.3)."""
    uretilenler = sablon_servisi.sablondan_uret(oturum, kimlik, istek)
    ozetler = sunum.gorev_ozetleri(oturum, uretilenler, date.today())
    return Sayfa(veriler=ozetler, sayfa=1, boyut=len(ozetler), toplam=len(ozetler))


@yonlendirici.get("/{gorev_id}", response_model=GorevDetayi, summary="Gorev detayi")
def detay(
    gorev_id: int,
    oturum: Oturum,
    kimlik: Kimlik = Depends(yetki("GET /gorevler/{id}")),
) -> GorevDetayi:
    gorev = gorev_servisi.gorev_getir(oturum, kimlik, gorev_id)
    return sunum.gorev_detayi(oturum, gorev, date.today())


@yonlendirici.patch("/{gorev_id}", response_model=GorevDetayi, summary="Gorev meta guncelle")
def guncelle(
    gorev_id: int,
    istek: GorevGuncelleme,
    oturum: Oturum,
    kimlik: Kimlik = Depends(yetki("PATCH /gorevler/{id}")),
) -> GorevDetayi:
    """`durum` bu endpoint'te KABUL EDILMEZ; semada alan yok."""
    gorev = gorev_servisi.gorev_getir(oturum, kimlik, gorev_id)
    for alan, deger in istek.model_dump(exclude_unset=True).items():
        setattr(gorev, alan, deger.value if hasattr(deger, "value") else deger)
    oturum.commit()
    return sunum.gorev_detayi(oturum, gorev, date.today())


@yonlendirici.post("/{gorev_id}/durum", response_model=GorevDetayi, summary="Durum degistir")
def durum_degistir(
    gorev_id: int,
    istek: DurumGecisiIstegi,
    oturum: Oturum,
    kimlik: Kimlik = Depends(yetki("POST /gorevler/{id}/durum")),
) -> GorevDetayi:
    """Gorev durumunu degistiren TEK yol. Gecis ve olay kaydi ayni transaction'da."""
    gorev = gorev_servisi.durum_degistir(oturum, kimlik, gorev_id, istek)
    return sunum.gorev_detayi(oturum, gorev, date.today())


@yonlendirici.get(
    "/{gorev_id}/olaylar", response_model=Sayfa[OlayYaniti], summary="Zaman cizelgesi"
)
def olaylar(
    gorev_id: int,
    oturum: Oturum,
    kimlik: Kimlik = Depends(yetki("GET /gorevler/{id}/olaylar")),
) -> Sayfa[OlayYaniti]:
    kayitlar = gorev_servisi.olaylari_getir(oturum, kimlik, gorev_id)
    return Sayfa(veriler=kayitlar, sayfa=1, boyut=len(kayitlar), toplam=len(kayitlar))


@yonlendirici.get(
    "/{gorev_id}/kriterler", response_model=Sayfa[KriterYaniti], summary="Kabul kriterleri"
)
def kriterler(
    gorev_id: int,
    oturum: Oturum,
    kimlik: Kimlik = Depends(yetki("GET /gorevler/{id}/kriterler")),
) -> Sayfa[KriterYaniti]:
    kayitlar = gorev_servisi.kriterleri_getir(oturum, kimlik, gorev_id)
    return Sayfa(veriler=kayitlar, sayfa=1, boyut=len(kayitlar), toplam=len(kayitlar))


@yonlendirici.patch(
    "/{gorev_id}/kriterler/{kriter_id}", response_model=KriterYaniti, summary="Kriter isaretle"
)
def kriter_isaretle(
    gorev_id: int,
    kriter_id: int,
    istek: KriterGuncelleme,
    oturum: Oturum,
    kimlik: Kimlik = Depends(yetki("PATCH /gorevler/{id}/kriterler/{kid}")),
) -> KriterYaniti:
    k = gorev_servisi.kriter_guncelle(
        oturum, kimlik, gorev_id, kriter_id, istek.karsilandi, istek.gerekce
    )
    return KriterYaniti(
        id=k.id, metin=k.metin, zorunlu=k.zorunlu, karsilandi=k.karsilandi, gerekce=k.gerekce
    )


@yonlendirici.get("/{gorev_id}/risk", response_model=RiskYaniti, summary="Risk skoru ve gerekcesi")
def risk(
    gorev_id: int,
    oturum: Oturum,
    kimlik: Kimlik = Depends(yetki("GET /gorevler/{id}/risk")),
) -> RiskYaniti:
    """Skor ONERIDIR; gerekce cumlesi zorunludur. Il sorumlusuna kapalidir."""
    gorev = gorev_servisi.gorev_getir(oturum, kimlik, gorev_id)
    sonuc = risk_servisi.riski_kaydet(oturum, gorev, date.today())
    oturum.commit()
    return RiskYaniti(
        gorev_id=gorev.id,
        skor=sonuc.skor,
        gerekce_metni=sonuc.gerekce_metni,
        hesap_zamani=None,
    )


@yonlendirici.post(
    "/{gorev_id}/risk/karar",
    response_model=OlayYaniti,
    status_code=201,
    summary="Risk onerisine karar ver",
)
def risk_karari(
    gorev_id: int,
    istek: RiskKarariIstegi,
    oturum: Oturum,
    kimlik: Kimlik = Depends(yetki("POST /gorevler/{id}/risk/karar")),
) -> OlayYaniti:
    """Skor bir ONERIDIR; nihai karar koordinatorundur ve BURADA loglanir.

    Denetim izine `tip='risk_karari'` bir satir yazar. Gorev durumuna dokunmaz:
    durum yalnizca durum makinesinden gecer. Modelin onerdigi ile insanin
    yaptigi boylece ayri ayri okunabilir.
    """
    gorev = gorev_servisi.gorev_getir(oturum, kimlik, gorev_id)
    olay = risk_servisi.risk_karari_kaydet(oturum, kimlik, gorev, istek.karar, istek.gerekce)
    return OlayYaniti(
        id=olay.id,
        tip=olay.tip,
        eski_durum=None,
        yeni_durum=None,
        aciklama=olay.aciklama,
        aktor_id=olay.aktor_id,
        aktor_ad=oturum.get(Kullanici, olay.aktor_id).ad,
        zaman=olay.zaman,
    )
