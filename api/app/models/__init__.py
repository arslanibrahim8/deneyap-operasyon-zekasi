"""SQLAlchemy modelleri — 15 tablo.

Tablo ve kolon adlari Turkce ve .claude/rules/10-veri-modeli.md listesinden sapmaz.
ORM alani ile kolon adi aynidir; Column("termin") gibi esleme yazilmaz.

Cekirdek (V0): kullanici, birim, baglam, gorev_sablonu, gorev, gorev_kriteri,
               gorev_olayi, risk_skoru
Bilgi   (V1): belge, parca, soru, yanit, atif, devir

gorev_olayi APPEND-ONLY: update/delete metodu yazilmaz, veritabani tetikleyicisi ile de
engellenir (kabul kriteri 4.2).
"""
