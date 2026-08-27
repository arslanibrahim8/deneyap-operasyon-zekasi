"""Dogrulanmis kaynak havuzunun calisma zamani yuzu.

Katalog ve dosya okuma app/data/katalog.py icinde (sqlalchemy'siz). Burada
yalnizca veritabanindan okuma ve dizin kurma var.

Asistan yalnizca AKTIF ve tarihi gecerli belgelerden yanit uretir. Suresi gecmis
surum SILINMEZ, dizinden cikarilir: celiski uyarisi onu hala okuyabilsin diye
kayitta kalir.
"""

from __future__ import annotations

from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.asistan import Aday, Dizin
from app.models import Belge, Parca


def veritabanindan_adaylar(
    oturum: Session, *, bugun: date, yalnizca_aktif: bool = True
) -> list[Aday]:
    """Yururlukteki belgelerin parcalari.

    Gecerlilik penceresi SORGUDA uygulanir: suresi gecmis kilavuzdan cevap
    uretmemek, asistanin en somut guvencesi.
    """
    sorgu = select(Parca, Belge).join(Belge, Parca.belge_id == Belge.id)
    if yalnizca_aktif:
        sorgu = sorgu.where(
            Belge.aktif.is_(True),
            Belge.gecerli_baslangic <= bugun,
            (Belge.gecerli_bitis.is_(None)) | (Belge.gecerli_bitis >= bugun),
        )
    return [
        Aday(
            parca_id=parca.id,
            belge_id=belge.id,
            belge_adi=belge.ad,
            surum=belge.surum,
            baslik=parca.baslik,
            madde_no=parca.madde_no,
            sayfa=parca.sayfa,
            metin=parca.metin,
        )
        for parca, belge in oturum.execute(sorgu).all()
    ]


def dizin_kur(oturum: Session, *, bugun: date) -> Dizin:
    """Calisma zamani dizini. Parca sayisi bu urunde yuzler mertebesinde;
    her istekte yeniden kurmak olcum edildi ve milisaniyeler surüyor."""
    return Dizin(veritabanindan_adaylar(oturum, bugun=bugun))
