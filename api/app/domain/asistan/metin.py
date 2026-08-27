"""Turkce metin normalizasyonu ve basliga duyarli bolumleme.

Bu modul sqlalchemy ve fastapi import etmez.

Neden kural motoru: hangi parcanin getirildigi TEKRARLANABILIR olmali. Atif
savunulabilir olacaksa, ayni soru ayni parcayi getirmeli. Buraya model sokulmaz.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

# Turkce buyuk-kucuk: 'I' -> 'ı', 'İ' -> 'i'. Python'un varsayilan lower()'i
# bunu yanlis yapar ve "İL" ile "il" eslesmez.
_KUCULTME = str.maketrans("IİÎÂÛÔ", "ıiiauo")

_KELIME = re.compile(r"[a-zçğıöşü0-9]+")

# "%20" -> "yüzde 20". Soruda "yüzde kaç", belgede "%20" yaziyor; ayni sey.
_YUZDE_ISARETI = re.compile(r"%\s*(?=\d)")

# ── Islev kelimeleri ─────────────────────────────────────────────────────────
# Bu liste Turkce DILBILGISINDEN turetilmistir; kiyas testinden degil. Ayrim
# onemli: getirme.py'deki yanit vermeme politikasi "sorunun terimi korpusta yok"
# kuralina dayanir ve soru kaliplari ("nedir", "hangi", "kac") korpusta zaten
# gecmez. Bunlar elenmezse her soru "cevaplanamaz" gorunur.
#
# DIKKAT: kelimeler TURKCE yazilir. Liste ASCII yazilirsa ("kac", "icin")
# hicbiri eslesmez, cunku kucult() yalnizca I/İ cevirir, aksan atmaz.
DURAK_KELIMELER = frozenset(
    {
        # soru kelimeleri
        "nedir",
        "ne",
        "neden",
        "niçin",
        "niye",
        "nasıl",
        "hangi",
        "hangisi",
        "kaç",
        "kaçtır",
        "kaçıncı",
        "nerede",
        "nereye",
        "nereden",
        "neler",
        "kim",
        "kime",
        "kimin",
        "kimler",
        "kimdir",
        "yüzde",
        "zaman",
        "zamana",
        "mi",
        "mu",
        "mı",
        "mü",
        "midir",
        "mudur",
        "mıdır",
        "müdür",
        # zamir ve isaret
        "ben",
        "sen",
        "biz",
        "siz",
        "onlar",
        "bu",
        "şu",
        "bunlar",
        "şunlar",
        "kendi",
        "kendisi",
        "onun",
        "bunun",
        "şunun",
        "ona",
        "buna",
        # baglac
        "ve",
        "veya",
        "ya",
        "ile",
        "ama",
        "fakat",
        "ancak",
        "çünkü",
        "ki",
        "ise",
        "de",
        "da",
        "hem",
        "yoksa",
        "yani",
        "ayrıca",
        "dolayısıyla",
        # ilgec
        "için",
        "gibi",
        "göre",
        "kadar",
        "beri",
        "doğru",
        "karşı",
        "rağmen",
        "üzere",
        "sonra",
        "önce",
        "dolayı",
        "itibaren",
        "boyunca",
        "birlikte",
        # belirteç ve niceleyici
        "bir",
        "birer",
        "her",
        "tüm",
        "bütün",
        "bazı",
        "hiç",
        "çok",
        "az",
        "daha",
        "en",
        "aynı",
        "diğer",
        "başka",
        "birkaç",
        "birçok",
        "tek",
        # surum karsilastirma belirtecleri — neyi degil, hangisini sorar
        "eski",
        "yeni",
        "önceki",
        "sonraki",
        "güncel",
        "mevcut",
        "şimdi",
        "artık",
        "halen",
        "hâlâ",
        "hala",
        "iken",
        "an",
        "tekrar",
        # yardimci fiil ve genel eylem kaliplari
        "olan",
        "olarak",
        "olur",
        "olmak",
        "oldu",
        "olması",
        "olup",
        "edilir",
        "edilen",
        "edilirse",
        "edilmesi",
        "eder",
        "etmek",
        "etmeli",
        "yapılır",
        "yapılan",
        "yapılması",
        "yapmak",
        "yapılırken",
        "bulunur",
        "gerekir",
        "gerekli",
        "var",
        "yok",
        "verilir",
        "alınır",
        "belirlenir",
        "uygulanır",
        "tarafından",
        "hâlinde",
        "halinde",
        "durumunda",
        "şeklinde",
        "biçiminde",
        # Yukaridaki listenin GOVDELENMIS hallerinden kacanlar. terimler() hem ham
        # kelimeyi hem govdeyi bu kumeye sorar; "olabilir" -> "olabi" listede
        # olmadigi icin BILINMEYEN TERIM sayiliyor ve guveni dusuruyordu.
        #
        # Listeyi tumden govdelemek denendi ve BIRAKILDI: "durum", "gerekçe",
        # "uygulama", "karşılık", "taraf" gibi bu urunun kendi icerik kelimeleri
        # de yutuluyordu. O yuzden yalnizca cakismasi olmayanlar elle eklendi.
        "olabi",
        "olmal",
        "alına",
        "edile",
        "kaçı",
        # BILEREK EKLENMEDI — icerik kelimeleriyle cakisiyorlar:
        #   "geçer" <- geçerlilik/geçerli   "serbe" <- serbest   "yapıl" <- yapılandırma
    }
)


def kucult(metin: str) -> str:
    """Turkce farkindali kucultme."""
    return metin.translate(_KUCULTME).lower()


# Sirali ek listesi: uzun ekler once denenir, yoksa kisa ek uzunu parcalar.
_EKLER = (
    # kip + sahis
    "melidir",
    "malidir",
    "mektedir",
    "maktadir",
    "mistir",
    "mistır",
    "mustur",
    "meli",
    "mali",
    "miştir",
    "muştur",
    "makta",
    "mekte",
    # cogul + iyelik + hal
    "larindan",
    "lerinden",
    "larina",
    "lerine",
    "larini",
    "lerini",
    "lardan",
    "lerden",
    "larin",
    "lerin",
    "lari",
    "leri",
    "lar",
    "ler",
    "sinin",
    "sinin",
    "sini",
    "sine",
    "siyle",
    "siyla",
    "ndan",
    "nden",
    "tan",
    "ten",
    "dan",
    "den",
    "nin",
    "nun",
    "nun",
    "nda",
    "nde",
    "yla",
    "yle",
    "dir",
    "tir",
    "dur",
    "tur",
    "mek",
    "mak",
    "si",
    "sı",
    "su",
    "sü",
    "yi",
    "yı",
    "yu",
    "yü",
    "in",
    "ın",
    "un",
    "ün",
    "im",
    "ım",
    "um",
    "üm",
    "na",
    "ne",
    "ya",
    "ye",
    "ta",
    "te",
    "da",
    "de",
    # cati ekleri — "girilmeli" ile "girmek" ayni koke insin
    "il",
    "ıl",
    "ul",
    "ül",
    # yalin unlu ekler en sona: "sınırı" -> "sınır"
    "i",
    "ı",
    "u",
    "ü",
)

# 4'ten kisa govde uretilmez: "zaman" -> "zam", "dosya" -> "dos" gibi
# cokusler anlami yok ediyordu.
_ASGARI_GOVDE = 4
_GOVDE_UZUNLUGU = 5


def govdele(kelime: str) -> str:
    """Kaba ama tekrarlanabilir Turkce govdeleme.

    En fazla uc ek soyulur ve govde 3 harften kisaltilmaz. Turkce sondan
    eklemeli oldugu icin ek soymak, sabit uzunlukta kirpmaktan cok daha iyi
    calisiyor: "yoklamalarini" ve "yoklama" ayni kovaya, "yonerge" ile
    "yonetici" ayri kovalara duser.

    Tam bir bicimbirim cozumleyicisi degil. Anlamsal getirmenin (pgvector
    kolonu semada hazir) yerini tutmaz; onun yokluğunda savunulabilir olani budur.
    """
    for _ in range(3):
        for ek in _EKLER:
            if kelime.endswith(ek) and len(kelime) - len(ek) >= _ASGARI_GOVDE:
                kelime = kelime[: -len(ek)]
                break
        else:
            break
    return kelime[:_GOVDE_UZUNLUGU]


def terimler(metin: str) -> list[str]:
    """Metni aranabilir govdelere cevirir.

    Sayilar korunur ve govdelenmez — "%20", "48 saat", "25 MB" bu belgelerde
    kuralin kendisidir; atilirsa cevap kaybolur.
    """
    hazir = _YUZDE_ISARETI.sub("yüzde ", kucult(metin))
    cikti: list[str] = []
    for ham in _KELIME.findall(hazir):
        if len(ham) < 2 or ham in DURAK_KELIMELER:
            continue
        if ham.isdigit():
            cikti.append(ham)
            continue
        govde = govdele(ham)
        # Govdeleme sonrasi da elenir: "kactir" -> "kac" bir soru kelimesidir.
        if govde in DURAK_KELIMELER or len(govde) < 2:
            continue
        cikti.append(govde)
    return cikti


# ── Basliga duyarli bolumleme ────────────────────────────────────────────────

_SAYFA = re.compile(r"\[SAYFA\s+(\d+)\]", re.IGNORECASE)
_MADDE = re.compile(r"^(madde\s+\d+(?:\.\d+)?)", re.IGNORECASE)
_BOLUM = re.compile(r"^(bölüm|kısım|ek)\s+\d+", re.IGNORECASE)


def _baslik_mi(satir: str) -> bool:
    """Baslik satiri: 'BÖLÜM 3: ...' veya bastan sona buyuk harf yazilmis satir.

    Madde satiri baslik SAYILMAZ; onun kendi deseni var ve icerik tasiyor.
    """
    if _MADDE.match(satir):
        return False
    if _BOLUM.match(satir):
        return True
    harfli = [k for k in satir if k.isalpha()]
    return len(harfli) >= 5 and satir == satir.upper()


@dataclass(frozen=True)
class HamParca:
    """Bolumlemenin ciktisi. Veritabanina yazilmadan once bu hali kullanilir."""

    sira: int
    baslik: str
    madde_no: str | None
    sayfa: int
    metin: str


def bolumle(ham_metin: str) -> list[HamParca]:
    """Belgeyi BOLUM basliklari ve Madde numaralarina gore parcalara ayirir.

    Sabit karakter penceresiyle kesmek yerine belgenin kendi hiyerarsisini
    kullaniyoruz: atif "Madde 4.2, sayfa 3" diyebilsin diye. Sabit pencerede
    atif "karakter 1200-1800" olurdu ve kimse dogrulayamazdi.
    """
    parcalar: list[HamParca] = []
    baslik = "Genel Hükümler"
    madde: str | None = None
    sayfa = 1
    tampon: list[str] = []
    sira = 0
    # Parcanin sayfasi ACILDIGI yerdir, kapandigi yer degil. [SAYFA n] isareti
    # tamponu kapatmadan sayfayi ilerlettigi icin kapanista damgalamak, parcayi
    # BIR SONRAKI sayfaya yazardi — ve atif yanlis sayfayi gosterirdi.
    acilis_sayfasi = 1

    def kapat() -> None:
        nonlocal tampon, sira
        govde = " ".join(tampon).strip()
        if govde:
            sira += 1
            parcalar.append(
                HamParca(
                    sira=sira,
                    baslik=baslik,
                    madde_no=madde,
                    sayfa=acilis_sayfasi,
                    metin=govde,
                )
            )
        tampon = []

    def biriktir(satir: str) -> None:
        nonlocal acilis_sayfasi
        if not tampon:
            acilis_sayfasi = sayfa
        tampon.append(satir)

    for satir in ham_metin.splitlines():
        s = satir.strip()
        if not s:
            continue

        sayfa_esleme = _SAYFA.search(s)
        if sayfa_esleme:
            sayfa = int(sayfa_esleme.group(1))
            continue

        if _baslik_mi(s):
            kapat()
            baslik = s.rstrip(":")
            continue

        madde_esleme = _MADDE.match(s)
        if madde_esleme:
            kapat()
            madde = madde_esleme.group(1).title()
            biriktir(s)
            continue

        biriktir(s)

    kapat()
    return parcalar
