"""Bildirim semalari — madde 6."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class BildirimYaniti(BaseModel):
    id: int
    # Tiklaninca gidilecek gorev (kriter 6.3)
    gorev_id: int
    gorev_basligi: str
    tip: str
    metin: str
    okundu: bool
    zaman: datetime
