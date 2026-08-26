"""Bildirim servisi — madde 6.

Bildirim kisiseldir: kapsam birim degil KULLANICI bazlidir.
"""

from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.domain.yetki import Kimlik, sahiplik_dogrula
from app.models import Bildirim, Gorev
from app.schemas.bildirim import BildirimYaniti


def bildirim_uret(
    oturum: Session, *, kullanici_id: int, gorev_id: int, tip: str, metin: str
) -> Bildirim | None:
    """Ayni gorev ve tip icin okunmamis bildirim varsa tekrar uretmez.

    Tarama her 15 dakikada bir kosuyor; bu kontrol olmadan kuyruk sisiyor.
    """
    var = oturum.scalar(
        select(Bildirim).where(
            Bildirim.kullanici_id == kullanici_id,
            Bildirim.gorev_id == gorev_id,
            Bildirim.tip == tip,
            Bildirim.okundu.is_(False),
        )
    )
    if var is not None:
        return None
    bildirim = Bildirim(kullanici_id=kullanici_id, gorev_id=gorev_id, tip=tip, metin=metin)
    oturum.add(bildirim)
    return bildirim


def bildirimleri_listele(
    oturum: Session, kimlik: Kimlik, atla: int, boyut: int
) -> tuple[list[BildirimYaniti], int]:
    temel = select(Bildirim).where(Bildirim.kullanici_id == kimlik.kullanici_id)
    toplam = oturum.scalar(select(func.count()).select_from(temel.subquery())) or 0
    satirlar = oturum.execute(
        select(Bildirim, Gorev.baslik)
        .join(Gorev, Gorev.id == Bildirim.gorev_id)
        .where(Bildirim.kullanici_id == kimlik.kullanici_id)
        .order_by(Bildirim.okundu.asc(), Bildirim.zaman.desc())
        .offset(atla)
        .limit(boyut)
    ).all()
    return [
        BildirimYaniti(
            id=b.id,
            gorev_id=b.gorev_id,
            gorev_basligi=baslik,
            tip=b.tip,
            metin=b.metin,
            okundu=b.okundu,
            zaman=b.zaman,
        )
        for b, baslik in satirlar
    ], int(toplam)


def okundu_isaretle(oturum: Session, kimlik: Kimlik, bildirim_id: int) -> None:
    bildirim = oturum.get(Bildirim, bildirim_id)
    if bildirim is None:
        from app.services.gorev_servisi import BulunamadiHatasi

        raise BulunamadiHatasi("Bildirim bulunamadi.")
    # Merkez birimi olmak baskasinin bildirimini okuma hakki vermez
    sahiplik_dogrula(kimlik, bildirim.kullanici_id)
    bildirim.okundu = True
    oturum.commit()
