"""Asistan servisi — soru, yanit, atif, devir orkestrasyonu.

Karar app/domain/asistan/motor.py icinde; burada yalnizca kalicilastirma var.
Yanit ve atiflari AYNI transaction'da yaziyoruz: atifsiz bir yanit satiri
"kaynaksiz cumle" demektir ve urunun iddiasini corutur.
"""

from __future__ import annotations

from datetime import date

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import ayarlar
from app.core.maskeleme import maskele
from app.domain.asistan.motor import yanitla
from app.domain.enums import Rol, YanitDurumu
from app.domain.yetki import Kimlik
from app.models import Atif, Belge, Birim, Devir, Gorev, Kullanici, Parca, Soru, Yanit
from app.schemas.asistan import (
    AsistanYaniti,
    AtifYaniti,
    DevirCevabi,
    DevirYaniti,
    SoruGecmisiYaniti,
)
from app.services.bildirim_servisi import bildirim_uret
from app.services.gorev_servisi import BulunamadiHatasi, gorev_getir
from app.services.istemler import ASISTAN_KULLANICI, ASISTAN_SISTEM
from app.services.kaynak_havuzu import dizin_kur
from app.services.model_istemcisi import metin_uret


def _yeniden_ifade(soru: str, kaynak: str) -> str | None:
    """Yerel model varsa kaynagi sade bir cevaba cevirir; yoksa None.

    Donen metin motor.py'de dayanak kontrolunden gecmeden KULLANILMAZ.
    """
    return metin_uret(ASISTAN_SISTEM, ASISTAN_KULLANICI.format(soru=soru, kaynak=kaynak))


def soru_sor(
    oturum: Session, kimlik: Kimlik, gorev_id: int, ham_metin: str, *, bugun: date
) -> AsistanYaniti:
    """Goreve gomulu soru. Kapsam kontrolu gorev_getir icinde yapilir."""
    gorev = gorev_getir(oturum, kimlik, gorev_id)

    # KVKK: maskeleme YAZMA yolunda. Ham metin diske hic yazilmaz.
    metin = maskele(ham_metin) or ""
    soru = Soru(gorev_id=gorev.id, kullanici_id=kimlik.kullanici_id, metin=metin)
    oturum.add(soru)
    oturum.flush()

    a = ayarlar()
    sonuc = yanitla(
        dizin_kur(oturum, bugun=bugun),
        metin,
        esik=a.asistan_guven_esigi,
        yeniden_ifade=_yeniden_ifade,
    )

    yanit = Yanit(
        soru_id=soru.id,
        metin=sonuc.metin,
        guven=sonuc.guven,
        durum=sonuc.durum.value,
    )
    oturum.add(yanit)
    oturum.flush()

    atiflar: list[AtifYaniti] = []
    for atif in sonuc.atiflar:
        oturum.add(Atif(yanit_id=yanit.id, parca_id=atif.parca_id))
        atiflar.append(
            AtifYaniti(
                belge=f"{atif.belge_adi} v{atif.surum}",
                madde=atif.madde_no,
                sayfa=atif.sayfa,
                parca_id=atif.parca_id,
            )
        )

    if sonuc.durum is YanitDurumu.DEVREDILDI:
        _devret(oturum, gorev, soru, sonuc.devir_gerekcesi)

    oturum.commit()
    return AsistanYaniti(
        metin=sonuc.metin,
        guven=sonuc.guven,
        atiflar=atiflar,
        durum=sonuc.durum,
        devir_gerekcesi=sonuc.devir_gerekcesi,
        celiski_uyarisi=sonuc.celiski_uyarisi,
        uretim_yolu=sonuc.uretim_yolu,
        dayanak_orani=sonuc.dayanak_orani,
    )


def _devret(oturum: Session, gorev: Gorev, soru: Soru, gerekce: str | None) -> None:
    """Yanitlanamayan soruyu koordinator kuyruguna dusurur ve haber verir.

    Kuyruga dusen soru kimsenin ekranina dusmezse devir bir kaybolma bicimidir;
    bildirim bu yuzden devrin parcasi.
    """
    koordinator = oturum.scalar(
        select(Kullanici).where(Kullanici.rol == Rol.KOORDINATOR.value).limit(1)
    )
    oturum.add(
        Devir(soru_id=soru.id, atanan_id=koordinator.id if koordinator else None, cevap=None)
    )
    if koordinator is not None:
        bildirim_uret(
            oturum,
            kullanici_id=koordinator.id,
            gorev_id=gorev.id,
            tip="devir",
            metin=f"Yanıtlanamayan soru devredildi: {soru.metin[:80]}"
            + (f" — {gerekce}" if gerekce else ""),
        )


def gorev_sorulari(oturum: Session, kimlik: Kimlik, gorev_id: int) -> list[SoruGecmisiYaniti]:
    """Gorevin soru-yanit gecmisi. Ekranda gorevin altinda durur."""
    gorev_getir(oturum, kimlik, gorev_id)  # kapsam kontrolu
    satirlar = oturum.execute(
        select(Soru, Yanit, Kullanici.ad)
        .join(Yanit, Yanit.soru_id == Soru.id)
        .join(Kullanici, Kullanici.id == Soru.kullanici_id)
        .where(Soru.gorev_id == gorev_id)
        .order_by(Soru.zaman.asc())
    ).all()

    return [
        SoruGecmisiYaniti(
            soru_id=soru.id,
            soru=soru.metin,
            soran=soran,
            zaman=soru.zaman,
            metin=yanit.metin,
            guven=yanit.guven,
            durum=YanitDurumu(yanit.durum),
            atiflar=_atiflari_cikar(oturum, yanit.id),
        )
        for soru, yanit, soran in satirlar
    ]


def _atiflari_cikar(oturum: Session, yanit_id: int) -> list[AtifYaniti]:
    satirlar = oturum.execute(
        select(Parca, Belge)
        .join(Atif, Atif.parca_id == Parca.id)
        .join(Belge, Belge.id == Parca.belge_id)
        .where(Atif.yanit_id == yanit_id)
    ).all()
    return [
        AtifYaniti(
            belge=f"{belge.ad} v{belge.surum}",
            madde=parca.madde_no,
            sayfa=parca.sayfa,
            parca_id=parca.id,
        )
        for parca, belge in satirlar
    ]


# ── Devir kuyrugu — koordinator ──────────────────────────────────────────────


def devirleri_listele(
    oturum: Session, atla: int, boyut: int, *, yalnizca_acik: bool = False
) -> tuple[list[DevirYaniti], int]:
    temel = select(Devir)
    if yalnizca_acik:
        temel = temel.where(Devir.cevap.is_(None))
    toplam = oturum.scalar(select(func.count()).select_from(temel.subquery())) or 0

    sorgu = (
        select(Devir, Soru, Gorev, Birim.il)
        .join(Soru, Soru.id == Devir.soru_id)
        .join(Gorev, Gorev.id == Soru.gorev_id)
        .join(Birim, Birim.id == Gorev.birim_id)
        .order_by(Devir.cevap.is_(None).desc(), Soru.zaman.desc())
        .offset(atla)
        .limit(boyut)
    )
    if yalnizca_acik:
        sorgu = sorgu.where(Devir.cevap.is_(None))

    return [
        DevirYaniti(
            id=devir.id,
            soru_id=soru.id,
            soru_metni=soru.metin,
            gorev_id=gorev.id,
            gorev_basligi=gorev.baslik,
            soran_il=il,
            cevap=devir.cevap,
            sss_adayi_mi=devir.sss_adayi_mi,
            zaman=soru.zaman,
        )
        for devir, soru, gorev, il in oturum.execute(sorgu).all()
    ], int(toplam)


def devir_cevapla(
    oturum: Session, kimlik: Kimlik, devir_id: int, girdi: DevirCevabi
) -> DevirYaniti:
    """Koordinator cevabi. Soruyu soran kisiye bildirim dusurur."""
    devir = oturum.get(Devir, devir_id)
    if devir is None:
        raise BulunamadiHatasi("Devir bulunamadi.")

    devir.cevap = maskele(girdi.cevap)
    devir.sss_adayi_mi = girdi.sss_adayi_mi
    devir.atanan_id = kimlik.kullanici_id

    soru = oturum.get(Soru, devir.soru_id)
    if soru is not None:
        bildirim_uret(
            oturum,
            kullanici_id=soru.kullanici_id,
            gorev_id=soru.gorev_id,
            tip="devir_cevabi",
            metin=f"Sorunuz koordinatör tarafından yanıtlandı: {soru.metin[:70]}",
        )
    oturum.commit()

    kayitlar, _ = devirleri_listele(oturum, 0, 1000)
    return next(d for d in kayitlar if d.id == devir_id)
