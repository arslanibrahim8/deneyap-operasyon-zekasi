"""Alan enum'lari — CLAUDE.md'deki tablo ile birebir.

Bu degerler degismez. Kodda string olarak gomulmez, buradan okunur.
"""

from __future__ import annotations

from enum import StrEnum


class Rol(StrEnum):
    MERKEZ_OPERASYON = "merkez_operasyon"
    IL_SORUMLUSU = "il_sorumlusu"
    KOORDINATOR = "koordinator"
    BILGI_YONETICISI = "bilgi_yoneticisi"
    YETKILI_YONETICI = "yetkili_yonetici"


class Durum(StrEnum):
    BEKLIYOR = "bekliyor"
    DEVAM_EDIYOR = "devam_ediyor"
    TAMAMLANDI = "tamamlandi"
    GECIKTI = "gecikti"


class Oncelik(StrEnum):
    DUSUK = "dusuk"
    ORTA = "orta"
    YUKSEK = "yuksek"
    KRITIK = "kritik"


class Kaynak(StrEnum):
    MANUEL = "manuel"
    GENELGE = "genelge"
    ICE_AKTARIM = "import"


class BaglamTuru(StrEnum):
    PROGRAM = "program"
    YARISMA = "yarisma"


class BirimTuru(StrEnum):
    IL = "il"
    MERKEZ = "merkez"


class YanitDurumu(StrEnum):
    YANITLANDI = "yanitlandi"
    DEVREDILDI = "devredildi"


class OlayTipi(StrEnum):
    OLUSTURULDU = "olusturuldu"
    DURUM_DEGISIKLIGI = "durum_degisikligi"
    KRITER_ISARETLENDI = "kriter_isaretlendi"
    ATANDI = "atandi"
    # Risk skoru bir ONERIDIR; nihai karari koordinator verir ve o karar loglanir
    # (CLAUDE.md, "yapay zeka tam olarak uc yerde" tablosu). Modelin onerisiyle
    # insanin karari denetim izinde ayirt edilebilir olmali.
    RISK_KARARI = "risk_karari"


class RiskKarari(StrEnum):
    """Koordinatorun risk onerisine verdigi yanit."""

    MUDAHALE = "mudahale"  # oneriye katiliyorum, aksiyona geciyorum
    IZLE = "izle"  # simdilik izlemede birakiyorum
    YOKSAY = "yoksay"  # bu skor bu gorev icin yaniltici
