"""Ortak test fikstureleri.

DIKKAT: tests/birim/ altindaki testler veritabanina BAGLANMAZ. Buraya DB'ye baglanan
bir fikstur eklenirse `make test-hizli` yavaslar, commit oncesi hook can sikici olur ve
ekip hook'u kapatir — koruma o an sifirlanir.

DB gerektiren fiksturler tests/duman/conftest.py icinde durur.
"""
