"""Sentetik veri — gercekci Turkce, KASTEN bozukluk enjekte edilmis.

Kusursuz veriyle yapilan demo inandirici olmuyor. Dort bozukluk profili
.claude/skills/sentetik-veri/bozukluk-profilleri.md dosyasindan birebir uygulanir:
  1 kronik geciken il      ~%60 gec tamamlanma
  2 asiri yuklenmis sorumlu 12-15 esazamanli acik gorev
  3 aciklamasiz kapatilan  15-20 gorev, zorunlu kriter isaretsiz
  4 son anda tamamlanan    ~%25

Idempotent: tekrar tekrar calisir, veri ikiye katlanmaz.
Zaman penceresi BUGUNE gore hesaplanir; sabit tarih gomulmez.
"""

from __future__ import annotations

import random
from datetime import UTC, date, datetime, timedelta

from sqlalchemy import delete, text
from sqlalchemy.orm import Session

from app.core.config import ayarlar
from app.core.guvenlik import parola_ozetle
from app.core.veritabani import OturumUret
from app.data.katalog import KAYNAK_DIZINI, KAYNAK_KATALOGU
from app.domain.asistan import bolumle
from app.domain.enums import BaglamTuru, BirimTuru, Durum, Kaynak, OlayTipi, Oncelik, Rol
from app.models import (
    Atif,
    Baglam,
    Belge,
    Bildirim,
    Birim,
    Devir,
    Gorev,
    GorevKriteri,
    GorevOlayi,
    GorevSablonu,
    Kullanici,
    Parca,
    RiskSkoru,
    Soru,
    Yanit,
)
from app.services.iller import ADLAR, ILLER, SOYADLAR

GOREV_KALIPLARI = (
    (
        "{donem} dönemi atölye envanter bildirimi",
        "İl atölyesindeki demirbaş listesi güncellenip merkeze iletilecek. EK-3 formu kullanılır.",
    ),
    (
        "{donem} başvuru duyurusunun il hesaplarından paylaşımı",
        "Merkezden gönderilen görsel ve metin il sosyal medya hesaplarında yayımlanacak.",
    ),
    (
        "{donem} dönemi öğrenci devam çizelgesi teslimi",
        "Aylık devam çizelgeleri imzalı olarak koordinatörlüğe iletilecek.",
    ),
    (
        "Atölye eğitmen değerlendirme formlarının toplanması",
        "Dönem sonu eğitmen değerlendirme formları öğrencilerden toplanıp sisteme girilecek.",
    ),
    (
        "{donem} tanıtım günü organizasyonu",
        "İl merkezinde tanıtım günü planlanacak, katılımcı listesi merkeze bildirilecek.",
    ),
    (
        "Laboratuvar güvenlik denetimi raporu",
        "Atölyedeki güvenlik ekipmanları kontrol edilip rapor yüklenecek.",
    ),
    (
        "Mezun öğrenci takip anketi uygulaması",
        "Geçen dönem mezunlarına takip anketi uygulanacak, sonuçlar özetlenecek.",
    ),
    (
        "Dönemlik malzeme talep listesinin iletilmesi",
        "Gelecek dönem için ihtiyaç duyulan malzeme listesi hazırlanıp gönderilecek.",
    ),
)

KRITER_KALIPLARI = (
    ("EK-3 formu eksiksiz dolduruldu", True),
    ("İl koordinatörü onayı alındı", True),
    ("Fotoğraflı belgeleme eklendi", False),
    ("Merkeze e-posta ile bildirildi", False),
)

SABLONLAR = (
    ("Dönemlik envanter bildirimi", 14),
    ("Duyuru paylaşımı", 5),
    ("Aylık devam çizelgesi", 7),
)


def _temizle(oturum: Session) -> None:
    """Idempotent olmak icin once temizler. gorev_olayi append-only tetikleyicisi
    DELETE'i engelledigi icin tetikleyici gecici olarak devre disi birakilir —
    bu YALNIZCA seed'e ozgu bir kacamaktir."""
    oturum.execute(text("ALTER TABLE gorev_olayi DISABLE TRIGGER trg_gorev_olayi_append_only"))
    for model in (
        Atif,
        Yanit,
        Devir,
        Soru,
        Bildirim,
        RiskSkoru,
        GorevOlayi,
        GorevKriteri,
        Gorev,
        GorevSablonu,
        Parca,
        Belge,
    ):
        oturum.execute(delete(model))
    oturum.execute(text("ALTER TABLE gorev_olayi ENABLE TRIGGER trg_gorev_olayi_append_only"))
    oturum.execute(delete(Kullanici))
    oturum.execute(delete(Birim))
    oturum.execute(delete(Baglam))
    oturum.commit()


def _olay(gorev_id: int, tip: OlayTipi, zaman: datetime, **kw: object) -> GorevOlayi:
    return GorevOlayi(gorev_id=gorev_id, tip=tip.value, zaman=zaman, **kw)  # type: ignore[arg-type]


# Il sorumlusu e-postasi BIRIM ID'sinden degil IL ADINDAN turetilir.
# Seed her kosusunda birim id'leri kayiyor (dizi sifirlanmiyor); id'ye bagli
# e-posta bir sonraki seed'den sonra var olmayan bir hesaba isaret ediyordu ve
# giris ekranindaki demo dugmesi calismiyordu.
_HARF = str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosucgiosu")


def il_epostasi(il: str) -> str:
    """'Şanlıurfa' -> 'sanliurfa@deneyap.test'. Kararli ve okunur."""
    slug = il.translate(_HARF).lower().replace(" ", "-")
    return f"{slug}@deneyap.test"


def _kaynaklari_yukle(oturum: Session, baglamlar: dict[str, Baglam]) -> tuple[int, int]:
    """Katalogdaki kilavuzlari belge + parca olarak yazar.

    Ayni yonergenin iki surumu de yuklenir: v1 pasif, v2 yururlukte. Celiski
    uyarisi ancak boyle gosterilebilir — tek surumlu bir havuzda "surum celiskisi"
    iddiasi kanitlanamaz.
    """
    belge_sayisi = parca_sayisi = 0
    for tanim in KAYNAK_KATALOGU:
        yol = KAYNAK_DIZINI / tanim.dosya
        if not yol.exists():
            continue
        belge = Belge(
            ad=tanim.ad,
            baglam_id=baglamlar[tanim.baglam.value].id,
            surum=tanim.surum,
            gecerli_baslangic=tanim.gecerli_baslangic,
            gecerli_bitis=tanim.gecerli_bitis,
            aktif=tanim.aktif,
        )
        oturum.add(belge)
        oturum.flush()
        belge_sayisi += 1
        for parca in bolumle(yol.read_text(encoding="utf-8")):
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
            parca_sayisi += 1
    return belge_sayisi, parca_sayisi


def calistir() -> dict[str, int]:
    a = ayarlar()
    rastgele = random.Random(a.seed_tohum)  # tekrarlanabilirlik
    bugun = date.today()
    baslangic = bugun - timedelta(days=a.seed_gecmis_ay * 30)
    ozet: dict[str, int] = {}

    with OturumUret() as oturum:
        _temizle(oturum)

        # ── Baglamlar ──────────────────────────────────────────────────────
        program = Baglam(tur=BaglamTuru.PROGRAM.value, ad="DENEYAP Türkiye", donem="2026 Güz")
        yarisma = Baglam(tur=BaglamTuru.YARISMA.value, ad="TEKNOFEST", donem="2026")
        oturum.add_all([program, yarisma])
        oturum.flush()
        belge_sayisi, parca_sayisi = _kaynaklari_yukle(
            oturum, {"program": program, "yarisma": yarisma}
        )

        # ── Birimler: 81 il + merkez ───────────────────────────────────────
        merkez = Birim(il="Merkez", tur=BirimTuru.MERKEZ.value)
        oturum.add(merkez)
        il_birimleri = [Birim(il=il, tur=BirimTuru.IL.value) for il in ILLER]
        oturum.add_all(il_birimleri)
        oturum.flush()

        # ── Kullanicilar ───────────────────────────────────────────────────
        ozet_parola = parola_ozetle(a.seed_demo_parola)
        kullanilan: set[str] = set()

        def _ad(i: int) -> str:
            for k in range(200):
                aday = f"{ADLAR[(i + k) % len(ADLAR)]} {SOYADLAR[(i * 7 + k) % len(SOYADLAR)]}"
                if aday not in kullanilan:
                    kullanilan.add(aday)
                    return aday
            return f"Kullanıcı {i}"

        il_sorumlulari: list[Kullanici] = []
        for i, birim in enumerate(il_birimleri):
            k = Kullanici(
                ad=_ad(i),
                eposta=il_epostasi(birim.il),
                parola_ozeti=ozet_parola,
                rol=Rol.IL_SORUMLUSU.value,
                birim_id=birim.id,
            )
            il_sorumlulari.append(k)
        oturum.add_all(il_sorumlulari)

        merkez_roller = [
            (Rol.MERKEZ_OPERASYON, "merkez@deneyap.test"),
            (Rol.KOORDINATOR, "koordinator@deneyap.test"),
            (Rol.BILGI_YONETICISI, "bilgi@deneyap.test"),
            (Rol.YETKILI_YONETICI, "yonetici@deneyap.test"),
        ]
        merkezciler = [
            Kullanici(
                ad=_ad(100 + i),
                eposta=eposta,
                parola_ozeti=ozet_parola,
                rol=rol.value,
                birim_id=merkez.id,
            )
            for i, (rol, eposta) in enumerate(merkez_roller)
        ]
        oturum.add_all(merkezciler)
        oturum.flush()
        merkez_op = merkezciler[0]

        # ── Sablonlar ──────────────────────────────────────────────────────
        oturum.add_all(
            GorevSablonu(
                ad=ad,
                varsayilan_kriterler=[{"metin": m, "zorunlu": z} for m, z in KRITER_KALIPLARI[:3]],
                varsayilan_sure=sure,
            )
            for ad, sure in SABLONLAR
        )
        oturum.flush()

        # ── Bozukluk profilleri icin kurbanlar ────────────────────────────
        kronik_il = il_birimleri[ILLER.index("Erzurum")]  # 1: kronik geciken il
        yuklu_sorumlu = il_sorumlulari[ILLER.index("Konya")]  # 2: asiri yuklenmis sorumlu
        sorumlu_haritasi = {k.birim_id: k for k in il_sorumlulari}

        gorevler: list[Gorev] = []
        olaylar: list[GorevOlayi] = []
        aciklamasiz_kapatilan = 0

        def _gorev_ekle(
            birim: Birim, termin: date, durum: Durum, oncelik: Oncelik, kaynak: Kaynak
        ) -> Gorev:
            baslik, aciklama = rastgele.choice(GOREV_KALIPLARI)
            sorumlu = sorumlu_haritasi[birim.id]
            g = Gorev(
                baslik=baslik.format(donem=rastgele.choice(("2026 Güz", "2026 Bahar", "2025 Güz"))),
                aciklama=aciklama,
                sorumlu_id=sorumlu.id,
                birim_id=birim.id,
                baglam_id=program.id,
                oncelik=oncelik.value,
                termin=termin,
                durum=durum.value,
                kaynak=kaynak.value,
                olusturma_zamani=datetime.combine(
                    termin - timedelta(days=rastgele.randint(10, 25)), datetime.min.time(), UTC
                ),
            )
            for metin, zorunlu in rastgele.sample(KRITER_KALIPLARI, k=rastgele.randint(2, 4)):
                g.kriterler.append(GorevKriteri(metin=metin, zorunlu=zorunlu))
            oturum.add(g)
            gorevler.append(g)
            return g

        # ── 6 aylik gecmis ────────────────────────────────────────────────
        for birim in il_birimleri:
            kronik = birim.id == kronik_il.id
            adet = rastgele.randint(6, 9)
            for _ in range(adet):
                termin = baslangic + timedelta(days=rastgele.randint(0, a.seed_gecmis_ay * 30 - 10))
                if termin >= bugun - timedelta(days=3):
                    continue
                _gorev_ekle(
                    birim,
                    termin,
                    Durum.TAMAMLANDI,
                    rastgele.choice(list(Oncelik)),
                    Kaynak.GENELGE,
                )
                gorev = gorevler[-1]
                oturum.flush()

                # Profil 1: kronik ilde %60 gec, digerlerinde ~%12
                gec_olasilik = 0.60 if kronik else 0.12
                gec = rastgele.random() < gec_olasilik
                # Profil 4: son anda tamamlanan ~%25
                son_anda = (not gec) and rastgele.random() < 0.33

                if gec:
                    bitis = termin + timedelta(days=rastgele.randint(4, 9))
                    basla = termin - timedelta(days=rastgele.randint(1, 4))
                elif son_anda:
                    bitis = termin - timedelta(days=rastgele.randint(0, 1))
                    basla = bitis  # termine kadar bekliyorda bekledi
                else:
                    bitis = termin - timedelta(days=rastgele.randint(3, 10))
                    basla = bitis - timedelta(days=rastgele.randint(2, 8))

                # Profil 3: aciklamasiz kapatilan 15-20 gorev
                aciklamasiz = aciklamasiz_kapatilan < 18 and rastgele.random() < 0.045
                if aciklamasiz:
                    aciklamasiz_kapatilan += 1
                    kapanis_notu = rastgele.choice(("ok", "yapıldı", "tamam"))
                else:
                    kapanis_notu = "Görev tamamlandı, belgeler merkeze iletildi."
                    for k in gorev.kriterler:
                        k.karsilandi = True

                olaylar.append(
                    _olay(
                        gorev.id,
                        OlayTipi.OLUSTURULDU,
                        datetime.combine(gorev.olusturma_zamani.date(), datetime.min.time(), UTC),
                        yeni_durum=Durum.BEKLIYOR.value,
                        aciklama="Görev oluşturuldu (genelge).",
                        aktor_id=merkez_op.id,
                    )
                )
                olaylar.append(
                    _olay(
                        gorev.id,
                        OlayTipi.DURUM_DEGISIKLIGI,
                        datetime.combine(basla, datetime.min.time(), UTC),
                        eski_durum=Durum.BEKLIYOR.value,
                        yeni_durum=Durum.DEVAM_EDIYOR.value,
                        aciklama="Çalışmaya başlandı.",
                        aktor_id=gorev.sorumlu_id,
                    )
                )
                olaylar.append(
                    _olay(
                        gorev.id,
                        OlayTipi.DURUM_DEGISIKLIGI,
                        datetime.combine(bitis, datetime.min.time(), UTC),
                        eski_durum=Durum.DEVAM_EDIYOR.value,
                        yeni_durum=Durum.TAMAMLANDI.value,
                        aciklama=kapanis_notu,
                        aktor_id=gorev.sorumlu_id,
                    )
                )

        # ── Acik gorevler: demo bunlar olmadan olmaz ──────────────────────
        demo_iller = [il_birimleri[ILLER.index(x)] for x in ("Ankara", "İzmir", "Trabzon", "Bursa")]
        acik_plan = [
            # (birim, termin farki, durum, oncelik) — negatif = termini gecmis
            (demo_iller[0], -2, Durum.BEKLIYOR, Oncelik.KRITIK),  # 6.1 taranmayi bekliyor
            (demo_iller[1], -5, Durum.DEVAM_EDIYOR, Oncelik.YUKSEK),
            (demo_iller[2], 3, Durum.BEKLIYOR, Oncelik.KRITIK),  # 6.2 T-3
            (demo_iller[3], 1, Durum.DEVAM_EDIYOR, Oncelik.YUKSEK),  # 6.2 T-1
            (kronik_il, 4, Durum.BEKLIYOR, Oncelik.YUKSEK),  # 6.4 riskli ama gecikmemis
        ]
        for birim, fark, durum, oncelik in acik_plan:
            g = _gorev_ekle(birim, bugun + timedelta(days=fark), durum, oncelik, Kaynak.GENELGE)
            oturum.flush()
            olaylar.append(
                _olay(
                    g.id,
                    OlayTipi.OLUSTURULDU,
                    datetime.combine(g.olusturma_zamani.date(), datetime.min.time(), UTC),
                    yeni_durum=Durum.BEKLIYOR.value,
                    aciklama="Görev oluşturuldu (genelge).",
                    aktor_id=merkez_op.id,
                )
            )
            if durum is Durum.DEVAM_EDIYOR:
                olaylar.append(
                    _olay(
                        g.id,
                        OlayTipi.DURUM_DEGISIKLIGI,
                        datetime.combine(bugun - timedelta(days=2), datetime.min.time(), UTC),
                        eski_durum=Durum.BEKLIYOR.value,
                        yeni_durum=Durum.DEVAM_EDIYOR.value,
                        aciklama="Çalışmaya başlandı.",
                        aktor_id=g.sorumlu_id,
                    )
                )

        # ── Zemin: her ilde is olsun ──────────────────────────────────────
        # Yukaridaki acik_plan kabul kriterlerini GOSTERMEK icin kurgulanmis 5
        # gorevdir; tek basina birakilinca 81 ilin 76'sinda "acik goreviniz yok"
        # yaziyordu. Juri rastgele bir il sorumlusuyla girip bos ekran gorurse
        # urunun calistigina degil, verinin sahte olduguna ikna olur.
        #
        # Terminler kasten UZAK (10-50 gun): risk sinyali Erzurum ve Konya'da
        # yogun kalsin, zemin gurultusu onlari bastirmasin.
        kurgulu = {kronik_il.id, yuklu_sorumlu.birim_id} | {b.id for b in demo_iller}
        for birim in il_birimleri:
            if birim.id in kurgulu or rastgele.random() > 0.75:
                continue
            for _ in range(rastgele.randint(1, 3)):
                durum = Durum.DEVAM_EDIYOR if rastgele.random() < 0.45 else Durum.BEKLIYOR
                g = _gorev_ekle(
                    birim,
                    bugun + timedelta(days=rastgele.randint(10, 50)),
                    durum,
                    rastgele.choice((Oncelik.DUSUK, Oncelik.ORTA, Oncelik.ORTA, Oncelik.YUKSEK)),
                    rastgele.choice((Kaynak.GENELGE, Kaynak.MANUEL)),
                )
                oturum.flush()
                olaylar.append(
                    _olay(
                        g.id,
                        OlayTipi.OLUSTURULDU,
                        datetime.combine(g.olusturma_zamani.date(), datetime.min.time(), UTC),
                        yeni_durum=Durum.BEKLIYOR.value,
                        aciklama="Görev oluşturuldu.",
                        aktor_id=merkez_op.id,
                    )
                )
                if durum is Durum.DEVAM_EDIYOR:
                    olaylar.append(
                        _olay(
                            g.id,
                            OlayTipi.DURUM_DEGISIKLIGI,
                            datetime.combine(
                                bugun - timedelta(days=rastgele.randint(1, 6)),
                                datetime.min.time(),
                                UTC,
                            ),
                            eski_durum=Durum.BEKLIYOR.value,
                            yeni_durum=Durum.DEVAM_EDIYOR.value,
                            aciklama="Çalışmaya başlandı.",
                            aktor_id=g.sorumlu_id,
                        )
                    )

        # Profil 2: asiri yuklenmis sorumlu — 14 esazamanli acik gorev
        yuklu_birim = next(b for b in il_birimleri if b.id == yuklu_sorumlu.birim_id)
        for i in range(14):
            g = _gorev_ekle(
                yuklu_birim,
                bugun + timedelta(days=rastgele.randint(2, 20)),
                Durum.BEKLIYOR if i % 3 else Durum.DEVAM_EDIYOR,
                rastgele.choice(list(Oncelik)),
                Kaynak.MANUEL,
            )
            oturum.flush()
            olaylar.append(
                _olay(
                    g.id,
                    OlayTipi.OLUSTURULDU,
                    datetime.combine(g.olusturma_zamani.date(), datetime.min.time(), UTC),
                    yeni_durum=Durum.BEKLIYOR.value,
                    aciklama="Görev oluşturuldu.",
                    aktor_id=merkez_op.id,
                )
            )

        oturum.add_all(olaylar)
        oturum.commit()

        ozet = {
            "birim": len(il_birimleri) + 1,
            "kullanici": len(il_sorumlulari) + len(merkezciler),
            "gorev": len(gorevler),
            "olay": len(olaylar),
            "aciklamasiz_kapatilan": aciklamasiz_kapatilan,
            "belge": belge_sayisi,
            "parca": parca_sayisi,
        }

    # Risk skorlarini hesapla — pano bunlar olmadan bos gorunur
    from app.services.risk_servisi import tum_riskleri_yenile

    with OturumUret() as oturum:
        ozet["risk_hesaplanan"] = tum_riskleri_yenile(oturum, bugun)

    return ozet


if __name__ == "__main__":
    sonuc = calistir()
    print("Sentetik veri yuklendi:")
    for anahtar, deger in sonuc.items():
        print(f"  {anahtar:24} {deger}")
