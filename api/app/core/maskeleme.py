"""KVKK maskeleme — YAZMA yolunda cagrilir.

Ham kisisel veri diske HIC yazilmaz; okuma aninda maskeleme yapilmaz cunku
o noktada is isten gecmis olur.

Maskelenenler: TC kimlik no (11 hane), telefon, e-posta, IBAN.
Ayrinti: .claude/rules/30-guvenlik-kvkk.md
"""

from __future__ import annotations

import re

# Sira onemli: IBAN once, yoksa icindeki rakam dizisi telefon sanilabilir.
DESENLER: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\bTR\d{2}[\s]?(?:\d{4}[\s]?){5}\d{2}\b", re.IGNORECASE), "[IBAN]"),
    (re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]+\b"), "[E-POSTA]"),
    (re.compile(r"\b(?:0[\s.-]?)?5\d{2}[\s.-]?\d{3}[\s.-]?\d{2}[\s.-]?\d{2}\b"), "[TELEFON]"),
    (re.compile(r"\b[1-9]\d{10}\b"), "[TC KIMLIK]"),
)


def maskele(metin: str | None) -> str | None:
    """Serbest metindeki kisisel verileri maskeler.

    soru.metin ve gorev_olayi.aciklama yazilmadan once buradan gecer.
    """
    if not metin:
        return metin
    for desen, yerine in DESENLER:
        metin = desen.sub(yerine, metin)
    return metin
