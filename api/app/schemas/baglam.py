"""Baglam semalari — program / yarisma.

Gorev olusturma formu `baglam_id` ZORUNLU alanini doldurmak zorunda; arayuzun
bunu ogrenecegi tek yer bu uctur. Sabit kodlanan bir id, seed her tazelendiginde
kirilir — demo sabahi bunu bulmak istemiyoruz.
"""

from __future__ import annotations

from pydantic import BaseModel

from app.domain.enums import BaglamTuru


class BaglamYaniti(BaseModel):
    id: int
    tur: BaglamTuru
    ad: str
    donem: str
