"""Kimlik dogrulama: JWT uretme/cozme ve argon2 parola.

Jeton yuku: kullanici_id, rol, birim_id, birim_tur. Kapsam bu yukten okunur;
her istekte veritabanina kullanici sorgusu atilmaz.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from jose import JWTError, jwt

from app.core.config import ayarlar

ALGORITMA = "HS256"
_ozetleyici = PasswordHasher()


def parola_ozetle(parola: str) -> str:
    return _ozetleyici.hash(parola)


def parola_dogrula(parola: str, ozet: str) -> bool:
    try:
        return _ozetleyici.verify(ozet, parola)
    except (VerifyMismatchError, Exception):  # noqa: B014 — argon2 birden fazla tip firlatir
        return False


def jeton_uret(*, kullanici_id: int, rol: str, birim_id: int, birim_tur: str) -> str:
    a = ayarlar()
    yuk: dict[str, Any] = {
        "sub": str(kullanici_id),
        "rol": rol,
        "birim_id": birim_id,
        "birim_tur": birim_tur,
        "exp": datetime.now(UTC) + timedelta(minutes=a.jwt_sure_dakika),
    }
    return jwt.encode(yuk, a.jwt_gizli_anahtar, algorithm=ALGORITMA)


def jeton_coz(jeton: str) -> dict[str, Any] | None:
    """Gecersiz veya suresi dolmus jetonda None doner."""
    try:
        return jwt.decode(jeton, ayarlar().jwt_gizli_anahtar, algorithms=[ALGORITMA])
    except JWTError:
        return None
