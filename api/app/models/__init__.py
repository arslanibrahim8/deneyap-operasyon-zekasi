"""SQLAlchemy modelleri — 15 tablo.

Tablo ve kolon adlari Turkce ve .claude/rules/10-veri-modeli.md listesinden sapmaz.
ORM alani ile kolon adi aynidir; Column("termin") gibi esleme yazilmaz.

Cekirdek (V0): kullanici, birim, baglam, gorev_sablonu, gorev, gorev_kriteri,
               gorev_olayi, risk_skoru, bildirim
Bilgi   (V1): belge, parca, soru, yanit, atif, devir

Her model buradan ithal edilir; alembic autogenerate Taban.metadata'yi bu dosya
uzerinden gorur. Yeni model eklenip buraya yazilmazsa migration'da GORUNMEZ.

gorev_olayi APPEND-ONLY: update/delete metodu yazilmaz, veritabani tetikleyicisi
ile de engellenir (kabul kriteri 4.2).
"""

from __future__ import annotations

from app.models.asistan import Atif, Devir, Soru, Yanit
from app.models.baglam import Baglam
from app.models.belge import Belge, Parca
from app.models.bildirim import Bildirim
from app.models.birim import Birim
from app.models.gorev import Gorev, GorevKriteri, GorevOlayi, GorevSablonu, RiskSkoru
from app.models.kullanici import Kullanici
from app.models.temel import Taban

__all__ = [
    "Atif",
    "Baglam",
    "Belge",
    "Bildirim",
    "Birim",
    "Devir",
    "Gorev",
    "GorevKriteri",
    "GorevOlayi",
    "GorevSablonu",
    "Kullanici",
    "Parca",
    "RiskSkoru",
    "Soru",
    "Taban",
    "Yanit",
]
