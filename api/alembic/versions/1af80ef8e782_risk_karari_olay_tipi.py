"""risk karari olay tipi

Revision ID: 1af80ef8e782
Revises: d755e4e8d839
Create Date: 2026-08-27 01:53:44.730872

KONTROL LISTESI (autogenerate bunlari kacirir):
  [ ] server_default degerleri
  [ ] kismi indeksler (WHERE'li) ve ivfflat indeksi
  [ ] tetikleyiciler — ozellikle gorev_olayi append-only
  [ ] downgrade() dolu mu
"""

from __future__ import annotations

from collections.abc import Sequence

import pgvector.sqlalchemy  # noqa: F401 — vector kolonlu migration'lar icin gerekli
import sqlalchemy as sa
from alembic import op


revision: str = "1af80ef8e782"
down_revision: str | None = "d755e4e8d839"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


ESKI_TIPLER = ("olusturuldu", "durum_degisikligi", "kriter_isaretlendi", "atandi")
YENI_TIPLER = ESKI_TIPLER + ("risk_karari",)


def _kisit(degerler: tuple[str, ...]) -> str:
    icerik = ", ".join(f"'{d}'" for d in degerler)
    return f"ALTER TABLE gorev_olayi ADD CONSTRAINT ck_gorev_olayi_tip CHECK (tip IN ({icerik}))"


def upgrade() -> None:
    """gorev_olayi.tip kisitina 'risk_karari' eklenir.

    Autogenerate CheckConstraint degisikligini GORMEZ (compare_type kapsaminda
    degil) ve ayrica ix_gorev_termin / ix_parca_embedding icin yanlislikla DROP
    uretti — ikisi de ilk migration'da elle yazilmisti. Uretilen govde atildi.

    Enum'lar native PG tipi degil String+CheckConstraint olarak saklaniyor; sebebi
    tam da bu: ALTER TYPE ADD VALUE geri alinamaz, boylece downgrade yazilabiliyor.
    """
    op.execute("ALTER TABLE gorev_olayi DROP CONSTRAINT ck_gorev_olayi_tip")
    op.execute(_kisit(YENI_TIPLER))


def downgrade() -> None:
    # Geri alirken once yeni tipteki satirlar temizlenir, yoksa kisit eklenemez.
    # gorev_olayi append-only tetikleyicisi DELETE'i engelledigi icin gecici
    # olarak devre disi birakilir — seed'deki ile ayni kacamak, tek fark burasi
    # bir sema geri alimi.
    op.execute("ALTER TABLE gorev_olayi DISABLE TRIGGER trg_gorev_olayi_append_only")
    op.execute("DELETE FROM gorev_olayi WHERE tip = 'risk_karari'")
    op.execute("ALTER TABLE gorev_olayi ENABLE TRIGGER trg_gorev_olayi_append_only")
    op.execute("ALTER TABLE gorev_olayi DROP CONSTRAINT ck_gorev_olayi_tip")
    op.execute(_kisit(ESKI_TIPLER))
