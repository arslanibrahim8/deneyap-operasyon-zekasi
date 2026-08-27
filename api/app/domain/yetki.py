"""Rol ve il/birim kapsam kontrolu — TDD zorunlu alan (b).

ERISIM sozlugu, .claude/rules/30-guvenlik-kvkk.md icindeki RBAC matrisinin
koddaki karsiligidir. Matriste tam erisim veya kapsamli erisim isaretli olan rol
burada izinli listededir; kapsam kisiti kapsam_dogrula() ile uygulanir.

Matris degisirse ONCE kural dosyasi, SONRA burasi guncellenir.
Bu modul sqlalchemy ve fastapi import etmez.
"""

from __future__ import annotations

from dataclasses import dataclass

from app.domain.enums import BirimTuru, Rol

MO, IS, KO, BY, YY = (
    Rol.MERKEZ_OPERASYON,
    Rol.IL_SORUMLUSU,
    Rol.KOORDINATOR,
    Rol.BILGI_YONETICISI,
    Rol.YETKILI_YONETICI,
)
HERKES = frozenset(Rol)


class YetkiHatasi(Exception):
    """Yetki veya kapsam ihlali. `kod` API sozlesmesindeki hata koduna karsilik gelir."""

    def __init__(self, kod: str, mesaj: str, http_kodu: int = 403) -> None:
        super().__init__(mesaj)
        self.kod = kod
        self.mesaj = mesaj
        self.http_kodu = http_kodu


@dataclass(frozen=True)
class Kimlik:
    """Jetondan okunan kimlik. Kapsam BURADAN turetilir, istekten degil."""

    kullanici_id: int
    rol: Rol
    birim_id: int
    birim_tur: BirimTuru


# ── RBAC matrisi ──────────────────────────────────────────────────────────
ERISIM: dict[str, frozenset[Rol]] = {
    "POST /oturum/giris": HERKES,
    "GET /oturum/ben": HERKES,
    "GET /gorevler": frozenset({MO, IS, KO, YY}),
    "POST /gorevler": frozenset({MO}),
    "GET /gorevler/{id}": frozenset({MO, IS, KO, YY}),
    "PATCH /gorevler/{id}": frozenset({MO, KO}),
    "POST /gorevler/{id}/durum": frozenset({MO, IS, KO}),
    "GET /gorevler/{id}/olaylar": frozenset({MO, IS, KO, YY}),
    "GET /gorevler/{id}/kriterler": frozenset({MO, IS, KO, YY}),
    "PATCH /gorevler/{id}/kriterler/{kid}": frozenset({IS, KO}),
    "POST /gorevler/sablondan": frozenset({MO}),
    "GET /gorevler/{id}/risk": frozenset({MO, KO, YY}),
    # Karari KO ve MO verir. YY okur ama karar vermez: denetleyen ile karar
    # veren ayni kisi degildir. IS zaten skoru gormuyor.
    "POST /gorevler/{id}/risk/karar": frozenset({MO, KO}),
    "GET /sablonlar": frozenset({MO, KO}),
    # Gorev olusturma ve belge yukleme formlarinin baglam_id kaynagi.
    # IS gorev olusturmaz; gordugu gorevin baglami govdede zaten geliyor.
    "GET /baglamlar": frozenset({MO, KO, BY, YY}),
    "POST /taslaklar/genelgeden": frozenset({MO}),
    "POST /gorevler/toplu": frozenset({MO}),
    "GET /bildirimler": HERKES,
    "POST /bildirimler/{id}/okundu": HERKES,
    "GET /belgeler": frozenset({MO, KO, BY}),
    "POST /belgeler": frozenset({BY}),
    "PATCH /belgeler/{id}": frozenset({BY}),
    "POST /gorevler/{id}/sorular": frozenset({MO, IS, KO}),
    "GET /gorevler/{id}/sorular": frozenset({MO, IS, KO, YY}),
    "GET /devirler": frozenset({KO}),
    "POST /devirler/{id}/cevap": frozenset({KO}),
    "GET /belgeler/celiskiler": frozenset({MO, KO, BY, YY}),
    "GET /raporlar/ozet": frozenset({MO, KO, YY}),
    "GET /raporlar/denetim-izi": frozenset({YY}),
    "GET /raporlar/icerik-boslugu": frozenset({BY, YY}),
    "GET /saglik": HERKES,
}


def rol_dogrula(kimlik: Kimlik, endpoint: str) -> None:
    """Rol bu endpoint'e hic erisemiyorsa 403 yetki_yok.

    Matriste kaydi olmayan endpoint de reddedilir: kayitsiz endpoint eklenmis sayilmaz.
    """
    izinli = ERISIM.get(endpoint)
    if izinli is None:
        raise YetkiHatasi(
            "yetki_yok",
            f"'{endpoint}' RBAC matrisinde tanımlı değil; erişim reddedildi.",
        )
    if kimlik.rol not in izinli:
        raise YetkiHatasi("yetki_yok", "Bu işlem için yetkiniz yok.")


def kapsam_dogrula(kimlik: Kimlik, kayit_birim_id: int) -> None:
    """Satir seviyesi kisit. Merkez birimi icin islemsiz, il birimi icin baglayici."""
    if kimlik.birim_tur is BirimTuru.MERKEZ:
        return
    if kayit_birim_id != kimlik.birim_id:
        raise YetkiHatasi("kapsam_disi", "Bu kayıt sizin sorumluluk alanınızda değil.")


def kapsam_birim_filtresi(kimlik: Kimlik) -> int | None:
    """Sorgunun WHERE'ine girecek birim kisiti. None = kisit yok (merkez).

    Sonuc filtrelemesi DEGIL. Once hepsini cekip Python'da elemek sayfalama
    toplamini bozar ve kacak acar.
    """
    return None if kimlik.birim_tur is BirimTuru.MERKEZ else kimlik.birim_id


def istenen_birim_dogrula(kimlik: Kimlik, istenen_birim_id: int | None) -> int | None:
    """Istekten gelen birim_id bir DARALTMADIR; kapsami genisletemez."""
    kapsam = kapsam_birim_filtresi(kimlik)
    if istenen_birim_id is None:
        return kapsam
    if kapsam is not None and istenen_birim_id != kapsam:
        raise YetkiHatasi("kapsam_disi", "Bu birim sizin sorumluluk alanınızda değil.")
    return istenen_birim_id


def sahiplik_dogrula(kimlik: Kimlik, kayit_kullanici_id: int) -> None:
    """Kisisel kuyruklar (bildirim) icin. Merkez birimi olmak yetki vermez."""
    if kayit_kullanici_id != kimlik.kullanici_id:
        raise YetkiHatasi("kapsam_disi", "Bu kayıt size ait değil.")
