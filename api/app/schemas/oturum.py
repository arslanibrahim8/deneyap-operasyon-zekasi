"""Oturum semalari — madde 1."""

from __future__ import annotations

from pydantic import BaseModel, Field


class GirisIstegi(BaseModel):
    # EmailStr DEGIL: giriste bicim dogrulamasi yanlis yer — kayitli bir adresi
    # reddetmemeli. Ayrica sentetik veri RFC 2606'nin sahte veri icin ayirdigi
    # .test alan adini kullaniyor ve email-validator onu "reserved" diye reddediyor.
    eposta: str = Field(min_length=3, max_length=160)
    parola: str = Field(min_length=1)


class GirisYaniti(BaseModel):
    erisim_jetonu: str
    rol: str
    birim_id: int
    # Rol yonlendirmesinin kaynagi: bes rol bes farkli acilisa duser (kriter 1.1)
    ad: str
    il: str


class BenYaniti(BaseModel):
    id: int
    ad: str
    eposta: str
    rol: str
    birim_id: int
    birim_tur: str
    il: str
