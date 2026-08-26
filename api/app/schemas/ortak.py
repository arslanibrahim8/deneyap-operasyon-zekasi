"""Ortak sema parcalari."""

from __future__ import annotations

from typing import Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class Sayfa(BaseModel, Generic[T]):
    """Liste donduren HER endpoint bu zarfi kullanir. Ciplak dizi donulmez."""

    veriler: list[T]
    sayfa: int
    boyut: int
    toplam: int
