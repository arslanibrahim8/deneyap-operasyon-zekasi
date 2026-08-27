"""Yonetici raporlari — madde 4'un tek ekran iddiasinin toplulastirilmis hali.

Uc rapor, uc ayri soruya cevap verir:

    ozet()            -> "operasyon nasil gidiyor"        (YY, MO, KO)
    denetim_izi()     -> "kim ne zaman ne yapti"          (YY)
    icerik_boslugu()  -> "hangi kilavuzu yazmaliyiz"      (BY, YY)

Hicbir sayi UYDURULMAZ: hepsi gorev, gorev_olayi, soru ve devir tablolarindan
sayilir. Il risk skoru da kural tabanlidir ve gerekce cumlesiyle birlikte doner —
kara kutu skor bu urunde hicbir yerde kabul edilmiyor.
"""

from __future__ import annotations

from collections import Counter
from datetime import date, datetime, timedelta

from sqlalchemy import Date, case, func, literal, select
from sqlalchemy.orm import Session

from app.core.config import ayarlar
from app.domain.enums import Durum
from app.domain.risk.kurallar import GECMIS_ASGARI_GOREV
from app.models import (
    Belge,
    Birim,
    Devir,
    Gorev,
    GorevOlayi,
    Kullanici,
    RiskSkoru,
    Soru,
    Yanit,
)
from app.schemas.rapor import (
    BrifingMaddesi,
    DenetimSatiri,
    DurumDagilimi,
    IcerikBoslugRaporu,
    IcerikBoslugu,
    IlRiski,
    OzetRaporu,
)
from app.services.belge_servisi import celiskileri_tara
from app.services.kaynak_havuzu import dizin_kur

ACIK = (Durum.BEKLIYOR.value, Durum.DEVAM_EDIYOR.value)

# Il risk skorunun agirliklari. Toplami 100; koda gomulu tek yer burasi ve
# her agirligin gerekce cumlesinde bir karsiligi var.
AGIRLIK_GECIKME_ORANI = 60
AGIRLIK_GECIKME_SURESI = 20
AGIRLIK_ACIK_RISK = 20
GECIKME_SURESI_TAVANI = 30  # gun; bunun otesi ayni siddet sayilir

SEVIYELER: tuple[tuple[int, str], ...] = ((60, "kritik"), (40, "yüksek"), (20, "orta"))


# ── Il riski ─────────────────────────────────────────────────────────────────
def _il_riski(
    *,
    birim_id: int,
    il: str,
    acik: int,
    geciken: int,
    riskli: int,
    ortalama_gecikme: float,
) -> IlRiski:
    """Kural tabanli il skoru. Gerekce cumlesi ZORUNLU (CLAUDE.md).

    Uc bilesen: gecikme orani, gecikmenin ne kadar surdugu ve henuz gecikmemis
    ama riskli gorev payi. Ucu de gorev tablosundan sayilir.
    """
    izlenen = acik + geciken
    gecikme_orani = geciken / izlenen if izlenen else 0.0
    sure_payi = min(ortalama_gecikme, GECIKME_SURESI_TAVANI) / GECIKME_SURESI_TAVANI
    risk_payi = riskli / acik if acik else 0.0

    # Kucuk orneklem frenі: tek gorevi olan ve o gorev geciken bir il, %100
    # gecikme oraniyla 43 gorevli bir ilin ustune cikiyordu. Risk motorundaki
    # GECMIS_ASGARI_GOREV disiplininin aynisi — oran, orneklem eşige ulasana
    # kadar dogru orantili sonumlenir. Sayilar degil, iddia yumusatilir.
    guven = min(1.0, izlenen / GECMIS_ASGARI_GOREV) if izlenen else 0.0

    skor = min(
        100,
        round(
            gecikme_orani * guven * AGIRLIK_GECIKME_ORANI
            + sure_payi * guven * AGIRLIK_GECIKME_SURESI
            + risk_payi * AGIRLIK_ACIK_RISK
        ),
    )

    parcalar: list[str] = []
    if geciken:
        parcalar.append(
            f"izlenen {izlenen} görevin {geciken} tanesi gecikmiş durumda "
            f"(%{gecikme_orani * 100:.0f})"
        )
    if ortalama_gecikme > 0:
        parcalar.append(f"ortalama gecikme {ortalama_gecikme:.0f} gün")
    if riskli:
        parcalar.append(f"{acik} açık görevin {riskli} tanesi henüz gecikmeden risk eşiğini aştı")
    if parcalar and guven < 1.0:
        parcalar.append(
            f"ancak ilde izlenen görev sayısı {izlenen} olduğu için skor düşürüldü — "
            f"bu kadar az görevden güvenilir oran çıkmaz"
        )
    gerekce = (
        f"{il}: " + ", ".join(parcalar) + "."
        if parcalar
        else f"{il}: gecikme ve risk işareti bulunmadı."
    )

    return IlRiski(
        birim_id=birim_id,
        il=il,
        acik_gorev=acik,
        geciken_gorev=geciken,
        riskli_gorev=riskli,
        ortalama_gecikme_gun=round(ortalama_gecikme, 1),
        gecikme_orani=round(gecikme_orani, 3),
        risk_skoru=skor,
        seviye=next((ad for esik, ad in SEVIYELER if skor >= esik), "düşük"),
        gerekce=gerekce,
    )


def _il_riskleri(oturum: Session, bugun: date, esik: int) -> list[IlRiski]:
    """Birim basina TEK sorgu. Il basina ayri sorgu atmak 81 sorgu demektir."""
    # date - date -> integer (PostgreSQL). literal(..., Date) olmadan parametre
    # metin olarak baglanir ve cikarma patlar.
    gecikme_gun = literal(bugun, Date) - Gorev.termin

    satirlar = oturum.execute(
        select(
            Birim.id,
            Birim.il,
            func.count(case((Gorev.durum.in_(ACIK), 1))),
            func.count(case((Gorev.durum == Durum.GECIKTI.value, 1))),
            func.count(case((RiskSkoru.skor >= esik, 1))),
            func.coalesce(
                func.avg(
                    case((Gorev.durum == Durum.GECIKTI.value, gecikme_gun))
                ),
                0,
            ),
        )
        .select_from(Birim)
        .join(Gorev, Gorev.birim_id == Birim.id)
        .outerjoin(RiskSkoru, RiskSkoru.gorev_id == Gorev.id)
        .where(Birim.il.isnot(None))
        .group_by(Birim.id, Birim.il)
    ).all()

    return sorted(
        (
            _il_riski(
                birim_id=birim_id,
                il=il,
                acik=int(acik or 0),
                geciken=int(geciken or 0),
                riskli=int(riskli or 0),
                ortalama_gecikme=float(ort or 0),
            )
            for birim_id, il, acik, geciken, riskli, ort in satirlar
        ),
        key=lambda r: (-r.risk_skoru, -r.geciken_gorev, r.il),
    )


# ── Ozet raporu ──────────────────────────────────────────────────────────────
def ozet(oturum: Session, *, bugun: date, en_fazla_il: int = 10) -> OzetRaporu:
    a = ayarlar()
    sayimlar = dict(
        oturum.execute(select(Gorev.durum, func.count()).group_by(Gorev.durum)).all()
    )
    dagilim = DurumDagilimi(
        bekliyor=int(sayimlar.get(Durum.BEKLIYOR.value, 0)),
        devam_ediyor=int(sayimlar.get(Durum.DEVAM_EDIYOR.value, 0)),
        tamamlandi=int(sayimlar.get(Durum.TAMAMLANDI.value, 0)),
        gecikti=int(sayimlar.get(Durum.GECIKTI.value, 0)),
    )
    toplam = sum(sayimlar.values())

    yaklasan = int(
        oturum.scalar(
            select(func.count())
            .select_from(Gorev)
            .where(
                Gorev.durum.in_(ACIK),
                Gorev.termin >= bugun,
                Gorev.termin <= bugun + timedelta(days=max(a.yaklasan_termin_gunleri)),
            )
        )
        or 0
    )
    riskli = int(
        oturum.scalar(
            select(func.count())
            .select_from(RiskSkoru)
            .join(Gorev, Gorev.id == RiskSkoru.gorev_id)
            .where(RiskSkoru.skor >= a.risk_esigi, Gorev.durum.in_(ACIK))
        )
        or 0
    )
    acik_devir = int(
        oturum.scalar(select(func.count()).select_from(Devir).where(Devir.cevap.is_(None))) or 0
    )

    iller = _il_riskleri(oturum, bugun, a.risk_esigi)
    tamamlanma = dagilim.tamamlandi / toplam if toplam else 0.0

    return OzetRaporu(
        bugun=datetime.combine(bugun, datetime.min.time()),
        toplam_gorev=toplam,
        durum_dagilimi=dagilim,
        tamamlanma_orani=round(tamamlanma, 3),
        geciken=dagilim.gecikti,
        yaklasan_termin=yaklasan,
        riskli=riskli,
        acik_devir=acik_devir,
        en_riskli_iller=iller[:en_fazla_il],
        brifing=_brifing(dagilim, tamamlanma, yaklasan, riskli, acik_devir, iller),
    )


def _brifing(
    dagilim: DurumDagilimi,
    tamamlanma: float,
    yaklasan: int,
    riskli: int,
    acik_devir: int,
    iller: list[IlRiski],
) -> list[BrifingMaddesi]:
    """Yoneticinin ekrana bakip okuyacagi dort cumle. Model yok; sayidan cumleye."""
    maddeler = [
        BrifingMaddesi(
            baslik="Genel durum",
            icerik=f"Tamamlanma oranı %{tamamlanma * 100:.0f}. "
            f"{dagilim.devam_ediyor} görev devam ediyor, {dagilim.bekliyor} görev henüz başlamadı.",
        )
    ]
    if dagilim.gecikti:
        en_kotu = iller[0] if iller else None
        ek = f" En yoğun gecikme {en_kotu.il} ilinde." if en_kotu and en_kotu.geciken_gorev else ""
        maddeler.append(
            BrifingMaddesi(
                baslik="Gecikme",
                icerik=f"{dagilim.gecikti} görev termini geçmiş durumda.{ek}",
            )
        )
    if riskli or yaklasan:
        maddeler.append(
            BrifingMaddesi(
                baslik="Önümüzdeki günler",
                icerik=f"{yaklasan} görevin termini yaklaşıyor; {riskli} görev henüz "
                f"gecikmedi ama risk eşiğini aştı. Müdahale penceresi bu görevlerde.",
            )
        )
    if acik_devir:
        maddeler.append(
            BrifingMaddesi(
                baslik="Bekleyen devir",
                icerik=f"Asistanın yanıtlayamadığı {acik_devir} soru koordinatör "
                f"kuyruğunda cevap bekliyor.",
            )
        )
    return maddeler


# ── Denetim izi ──────────────────────────────────────────────────────────────
def denetim_izi(
    oturum: Session,
    atla: int,
    boyut: int,
    *,
    gorev_id: int | None = None,
    birim_id: int | None = None,
) -> tuple[list[DenetimSatiri], int]:
    """gorev_olayi APPEND-ONLY tablosunun okunabilir hali.

    Bu tabloda silme ve guncelleme veritabani tetikleyicisiyle engellenir
    (kabul kriteri 4.2); rapor yalnizca okur.
    """
    temel = (
        select(GorevOlayi)
        .join(Gorev, Gorev.id == GorevOlayi.gorev_id)
    )
    if gorev_id is not None:
        temel = temel.where(GorevOlayi.gorev_id == gorev_id)
    if birim_id is not None:
        temel = temel.where(Gorev.birim_id == birim_id)
    toplam = oturum.scalar(select(func.count()).select_from(temel.subquery())) or 0

    sorgu = (
        select(GorevOlayi, Gorev.baslik, Birim.il, Kullanici.ad)
        .join(Gorev, Gorev.id == GorevOlayi.gorev_id)
        .join(Birim, Birim.id == Gorev.birim_id)
        .outerjoin(Kullanici, Kullanici.id == GorevOlayi.aktor_id)
        .order_by(GorevOlayi.zaman.desc(), GorevOlayi.id.desc())
        .offset(atla)
        .limit(boyut)
    )
    if gorev_id is not None:
        sorgu = sorgu.where(GorevOlayi.gorev_id == gorev_id)
    if birim_id is not None:
        sorgu = sorgu.where(Gorev.birim_id == birim_id)

    return [
        DenetimSatiri(
            id=olay.id,
            gorev_id=olay.gorev_id,
            gorev_basligi=baslik,
            il=il,
            tip=olay.tip,
            eski_durum=olay.eski_durum,
            yeni_durum=olay.yeni_durum,
            aciklama=olay.aciklama,
            aktor_ad=ad or "Sistem",  # aktor_id NULL = zamanlanmis is
            zaman=olay.zaman,
        )
        for olay, baslik, il, ad in oturum.execute(sorgu).all()
    ], int(toplam)


# ── Icerik boslugu ───────────────────────────────────────────────────────────
def icerik_boslugu(
    oturum: Session, *, bugun: date, en_fazla: int = 15
) -> IcerikBoslugRaporu:
    """Kaynak havuzunun cevaplayamadigi terimler.

    Devredilen sorulardan, dizinin HIC gormedigi terimler cikarilir. Bilgi
    yoneticisine "hangi kilavuz eksik" sorusunun somut cevabi budur; tahmin degil,
    gercekten sorulmus ve cevaplanamamis sorulardan sayilir.
    """
    toplam_soru = int(oturum.scalar(select(func.count()).select_from(Soru)) or 0)
    devredilenler = list(
        oturum.execute(
            select(Soru.metin)
            .join(Yanit, Yanit.soru_id == Soru.id)
            .where(Yanit.durum == "devredildi")
        ).scalars()
    )

    dizin = dizin_kur(oturum, bugun=bugun)
    sayac: Counter[str] = Counter()
    ornekler: dict[str, str] = {}
    for metin in devredilenler:
        for terim in dizin.bilinmeyen_terimler(metin):
            sayac[terim] += 1
            ornekler.setdefault(terim, metin)

    return IcerikBoslugRaporu(
        toplam_soru=toplam_soru,
        devredilen=len(devredilenler),
        devir_orani=round(len(devredilenler) / toplam_soru, 3) if toplam_soru else 0.0,
        bosluklar=[
            IcerikBoslugu(terim=terim, kez=kez, ornek_soru=ornekler[terim])
            for terim, kez in sayac.most_common(en_fazla)
        ],
        celiskiler=celiskileri_tara(oturum, bugun=bugun),
    )


def belge_sayisi(oturum: Session) -> int:
    """Kaynak havuzu bos mu — arayuzdeki bos durum metni bunu kullanir."""
    return int(oturum.scalar(select(func.count()).select_from(Belge)) or 0)
