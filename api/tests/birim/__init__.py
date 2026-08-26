"""Birim testleri — TDD ZORUNLU. DB yok, HTTP yok, mock yok.

  test_durum_makinesi.py  (a) gecerli/gecersiz gecisler, aciklama zorunlulugu, kalite kapisi
  test_yetki.py           (b) RBAC matrisindeki her hucre; kapsam genisletme denemeleri
  test_risk_skoru.py      (c) her kural: puan + GEREKCE CUMLESI PARCASI + esik davranisi

Once basarisiz test, sonra kod. `make test-hizli` ve commit oncesi hook bu dizini kosar.
"""
