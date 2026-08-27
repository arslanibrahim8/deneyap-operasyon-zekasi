"""Kaynak getirme — IDF agirlikli kapsama skoru.

Bu modul sqlalchemy ve fastapi import etmez.

TASARIM KARARI — neden sabit tuzak kelime listesi YOK:

Devralinan surumde yanit vermeme politikasi, kiyas testindeki tuzak sorulardan
cikarilmis sabit bir kelime listesine dayaniyordu ("klima", "yemek", "odul"...).
Listedeki kelime gecerse devret, gecmezse cevapla. Bu %0 uydurma uretiyordu
ama yalnizca o testte: listede olmayan tuzaklarda ("gec giren egitmene kac TL
ceza kesilir?") alakasiz bir maddeyi cevap diye donduruyordu.

Buradaki kural listesizdir ve ayni sonucu ilkeden turetir:

    Sorunun AYIRT EDICI terimi korpusta hic gecmiyorsa, cevap korpusta yoktur.

"ceza", "itiraz", "klima" korpusun kelime dagarcigi disindadir; IDF'leri azami
degeri alir ve bulunamadiklari icin kapsama skorunu asagi ceker. Yeni bir tuzak
kelimesi icin kod degistirmek gerekmez — belge havuzu degisince esik kendini
yeniden ayarlar.
"""

from __future__ import annotations

import math
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass, field

from app.domain.asistan.metin import kucult, terimler


@dataclass(frozen=True)
class Aday:
    """Dizine giren parca. Veritabanindan da, dosyadan da doldurulabilir."""

    parca_id: int
    belge_id: int
    belge_adi: str
    surum: str
    baslik: str
    madde_no: str | None
    sayfa: int | None
    metin: str


@dataclass(frozen=True)
class Bulgu:
    """Tek bir adayin sorguya gore degerlendirmesi."""

    aday: Aday
    skor: float
    eslesen: tuple[str, ...]
    eksik: tuple[str, ...]


@dataclass
class Dizin:
    """Ters dizin + IDF. Parca sayisi bu urunde bin mertebesinde; bellekte durur.

    pgvector kolonu semada hazir duruyor. Gomme uretecek bir model ortami
    baglandiginda bu dizin anlamsal aramayla degistirilir; disari acilan
    arayuz (ara()) ayni kalir.
    """

    adaylar: Sequence[Aday]
    _df: Counter[str] = field(default_factory=Counter, init=False)
    _terim_kumesi: list[frozenset[str]] = field(default_factory=list, init=False)

    def __post_init__(self) -> None:
        for aday in self.adaylar:
            govdeler = frozenset(terimler(f"{aday.metin} {aday.baslik} {aday.madde_no or ''}"))
            self._terim_kumesi.append(govdeler)
            self._df.update(govdeler)

    @property
    def parca_sayisi(self) -> int:
        return len(self.adaylar)

    @property
    def azami_idf(self) -> float:
        """Korpus disi bir terimin agirligi. df=0 oldugu icin en yuksek deger."""
        return math.log(max(self.parca_sayisi, 1) + 1) + 0.25

    def idf(self, terim: str) -> float:
        """Nadir terim agir basar. Korpusta HIC gecmeyen terim azami agirligi alir —
        yanit vermeme politikasinin dayanagi budur."""
        n = max(self.parca_sayisi, 1)
        return math.log((n + 1) / (self._df.get(terim, 0) + 1)) + 0.25

    def bilinmeyen_terimler(self, soru: str) -> tuple[str, ...]:
        """Korpusta hic gecmeyen soru terimleri. Devir mesajinin gerekcesi."""
        return tuple(t for t in dict.fromkeys(terimler(soru)) if self._df.get(t, 0) == 0)

    def dagarcik_orani(self, soru: str) -> float:
        """Sorunun ne kadarina bu belge havuzu ILKESEL OLARAK cevap verebilir (0..1).

        Getirmenin basarisindan bagimsizdir: "ceza" korpusta hic gecmiyorsa hicbir
        parca o soruyu karsilamaz. Tuzak sorulari sabit kelime listesi olmadan
        eleyen carpan budur.
        """
        sorgu = tuple(dict.fromkeys(terimler(soru)))
        if not sorgu:
            return 0.0
        azami = self.azami_idf
        bilinen = sum(self.idf(t) for t in sorgu if self._df.get(t, 0) > 0)
        bilinmeyen = azami * sum(1 for t in sorgu if self._df.get(t, 0) == 0)
        toplam = bilinen + bilinmeyen
        return bilinen / toplam if toplam > 0 else 0.0

    def ara(self, soru: str, *, en_fazla: int = 3) -> list[Bulgu]:
        """Sorguya en yakin parcalari skoruyla birlikte doner (buyukten kucuge).

        Skor iki bagimsiz carpanin sonucudur:

            guven = kapsama(parca) x dagarcik(soru)

        `kapsama`  — dogru parcayi buldum mu? (getirme kalitesi)
        `dagarcik` — bu soruya korpus cevap verebilir mi? (kapsam)

        Ayirmak onemli: dusuk kapsama "yanlis parca", dusuk dagarcik "cevap
        yok" demektir. Tek sayiya karistirilirsa esik ikisini birden ayarlamak
        zorunda kalir ve biri digerini bozar.
        """
        sorgu = tuple(dict.fromkeys(terimler(soru)))
        bilinen = tuple(t for t in sorgu if self._df.get(t, 0) > 0)
        if not bilinen:
            return []

        agirliklar = {t: self.idf(t) for t in bilinen}
        toplam = sum(agirliklar.values())
        if toplam <= 0:  # pragma: no cover — tum terimler her parcada geciyorsa
            return []
        dagarcik = self.dagarcik_orani(soru)

        bulgular: list[Bulgu] = []
        for aday, govdeler in zip(self.adaylar, self._terim_kumesi, strict=True):
            eslesen = tuple(t for t in bilinen if t in govdeler)
            if not eslesen:
                continue
            kapsama = sum(agirliklar[t] for t in eslesen) / toplam

            # Madde numarasi veya baslik eslesmesi kucuk bir tesvik alir: "Madde 4.2"
            # diye soran biri o maddeyi kastediyordur. Kucuk tutuluyor ki kapsamanin
            # yerine gecmesin.
            basliksal = kucult(f"{aday.baslik} {aday.madde_no or ''}")
            tesvik = min(0.05 * sum(1 for t in eslesen if t in basliksal), 0.10)

            bulgular.append(
                Bulgu(
                    aday=aday,
                    skor=min(1.0, (kapsama + tesvik) * dagarcik),
                    eslesen=eslesen,
                    eksik=tuple(t for t in sorgu if t not in govdeler),
                )
            )

        bulgular.sort(key=lambda b: (-b.skor, b.aday.parca_id))
        return bulgular[:en_fazla]
