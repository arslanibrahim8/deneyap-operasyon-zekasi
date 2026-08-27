"""parca basligi

Revision ID: d755e4e8d839
Revises: ca0488aea6b8
Create Date: 2026-08-27 01:47:42.582633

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


revision: str = "d755e4e8d839"
down_revision: str | None = "ca0488aea6b8"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # NOT: autogenerate ayrica ix_gorev_termin (kismi indeks) ve ix_parca_embedding
    # (ivfflat) icin DROP uretmisti. Ikisi de ilk migration'da ELLE yazildi;
    # autogenerate onlari "modelde yok" sanip siliyor. Silinseydi termin taramasi
    # tam tarama yapar, pgvector'e gecildiginde de indeks kaybolurdu. Kaldirildi.
    op.add_column(
        "parca",
        sa.Column("baslik", sa.String(length=255), server_default=sa.text("''"), nullable=False),
    )


def downgrade() -> None:
    op.drop_column("parca", "baslik")
