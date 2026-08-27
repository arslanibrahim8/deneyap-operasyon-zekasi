"""Kaynak kutuphanesi servisi — belge yukleme, bolumleme, surumleme.

Belge SILINMEZ. Yeni surum yuklenince eskisi `aktif=false` ve `gecerli_bitis`
ile pasife alinir; kayitta kalir cunku celiski uyarisi onu okuyabilmeli
("eski surumde %25 idi, yururlukteki %20").
"""

from __future__ import annotations

from datetime import date, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.domain.asistan import Aday, bolumle, celiskileri_bul
from app.models import Belge, Parca
from app.schemas.belge import BelgeGuncelleme, BelgeYaniti, BelgeYukleme
from app.services.gorev_servisi import BulunamadiHatasi
from app.services.kaynak_havuzu import veritabanindan_adaylar


def _yanit(oturum: Session, belge: Belge) -> BelgeYaniti:
    sayi = oturum.scalar(select(func.count()).select_from(Parca).where(Parca.belge_id == belge.id))
    return BelgeYaniti(
        id=belge.id,
        ad=belge.ad,
        baglam_id=belge.baglam_id,
        surum=belge.surum,
        gecerli_baslangic=belge.gecerli_baslangic,
        gecerli_bitis=belge.gecerli_bitis,
        aktif=belge.aktif,
        parca_sayisi=int(sayi or 0),
    )


def belgeleri_listele(
    oturum: Session, atla: int, boyut: int, *, baglam_id: int | None, aktif: bool | None
) -> tuple[list[BelgeYaniti], int]:
    sorgu = select(Belge)
    if baglam_id is not None:
        sorgu = sorgu.where(Belge.baglam_id == baglam_id)
    if aktif is not None:
        sorgu = sorgu.where(Belge.aktif.is_(aktif))

    toplam = oturum.scalar(select(func.count()).select_from(sorgu.subquery())) or 0
    kayitlar = list(
        oturum.scalars(
            sorgu.order_by(Belge.aktif.desc(), Belge.ad.asc(), Belge.surum.desc())
            .offset(atla)
            .limit(boyut)
        )
    )
    return [_yanit(oturum, b) for b in kayitlar], int(toplam)


def belge_yukle(oturum: Session, girdi: BelgeYukleme) -> BelgeYaniti:
    """Yukleme + bolumleme + indeksleme tek islemde.

    Ayni addaki onceki AKTIF surum otomatik pasife alinir: iki surum ayni anda
    yururlukte olamaz, yoksa asistan hangisinden cevap verdigini savunamaz.
    """
    onceki = list(oturum.scalars(select(Belge).where(Belge.ad == girdi.ad, Belge.aktif.is_(True))))
    for eski in onceki:
        eski.aktif = False
        if eski.gecerli_bitis is None:
            eski.gecerli_bitis = girdi.gecerli_baslangic - timedelta(days=1)

    belge = Belge(
        ad=girdi.ad,
        baglam_id=girdi.baglam_id,
        surum=girdi.surum,
        gecerli_baslangic=girdi.gecerli_baslangic,
        gecerli_bitis=girdi.gecerli_bitis,
        aktif=True,
    )
    oturum.add(belge)
    oturum.flush()

    for parca in bolumle(girdi.metin):
        oturum.add(
            Parca(
                belge_id=belge.id,
                metin=parca.metin,
                baslik=parca.baslik,
                madde_no=parca.madde_no,
                sayfa=parca.sayfa,
                embedding=None,  # gomme ureten model ortami baglaninca doldurulur
            )
        )
    oturum.commit()
    return _yanit(oturum, belge)


def belge_guncelle(oturum: Session, belge_id: int, girdi: BelgeGuncelleme) -> BelgeYaniti:
    """Pasife alma. Silme YOK."""
    belge = oturum.get(Belge, belge_id)
    if belge is None:
        raise BulunamadiHatasi("Belge bulunamadi.")
    if girdi.aktif is not None:
        belge.aktif = girdi.aktif
    if girdi.gecerli_bitis is not None:
        belge.gecerli_bitis = girdi.gecerli_bitis
    oturum.commit()
    return _yanit(oturum, belge)


def celiskileri_tara(oturum: Session, *, bugun: date) -> list[dict]:
    """Havuzdaki TUM belgeler arasinda sayisal kural celiskisi arar.

    Pasif surumler de dahil edilir — celiskinin yarisi zaten eski surumdedir.
    """
    adaylar: list[Aday] = veritabanindan_adaylar(oturum, bugun=bugun, yalnizca_aktif=False)
    return [
        {
            "konu": c.konu,
            "birim": c.birim,
            "kaynak_a": c.kaynak_a,
            "deger_a": c.deger_a,
            "kaynak_b": c.kaynak_b,
            "deger_b": c.deger_b,
            "uyari": c.uyari,
        }
        for c in celiskileri_bul(adaylar)
    ]
