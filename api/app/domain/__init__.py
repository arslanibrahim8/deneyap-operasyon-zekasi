"""Saf is kurallari. TDD ZORUNLU ALAN.

Bu paket sqlalchemy ve fastapi IMPORT ETMEZ. Sebep: durum makinesi, yetki ve risk
skoru testleri veritabani olmadan, milisaniyeler icinde kosabilsin.
`make test-hizli` ve commit oncesi hook buna dayaniyor.

Buraya ne girer:
  enums.py          — rol, durum, oncelik, kaynak, baglam turu, yanit durumu
  durum_makinesi.py — (a) gecerli gecisler, aciklama zorunlulugu, kapanis kalite kapisi
  yetki.py          — (b) rol ve il/birim kapsam kurallari
  risk/kurallar.py  — (c) risk kurallari; her kural bir gerekce cumlesi parcasi URETIR
  risk/motor.py     — kurallari kosar, puanlari toplar, gerekce cumlesini birlestirir

Once test, sonra kod. Ayrinti:
  .claude/rules/40-kod-standardi.md
  .claude/skills/risk-skoru-kurali/SKILL.md
"""
