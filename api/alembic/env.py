"""Alembic ortami.

Baglanti dizesi DATABASE_URL ortam degiskeninden okunur; alembic.ini'ye yazilmaz.
Modeller app.models altinda tanimlandikca autogenerate calisir.

UYARI: autogenerate kismi indeksleri, ivfflat indeksini ve gorev_olayi append-only
tetikleyicisini KACIRIR. Uretilen dosyayi her zaman oku.
Ayrinti: .claude/skills/migration-yazma/SKILL.md
"""

from __future__ import annotations

import os
from logging.config import fileConfig

from sqlalchemy import engine_from_config, pool

from alembic import context

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

veritabani_url = os.getenv("DATABASE_URL")
if not veritabani_url:
    raise RuntimeError(
        "DATABASE_URL tanimli degil. .env dosyasini kontrol et (cp .env.example .env)."
    )
config.set_main_option("sqlalchemy.url", veritabani_url)

# Yeni model app.models altinda tanimlanip Taban'i miras aldiginda otomatik gorulur.
from app.models import Taban  # noqa: E402

target_metadata = Taban.metadata


def cevrimdisi_calistir() -> None:
    """Veritabanina baglanmadan SQL uret."""
    context.configure(
        url=config.get_main_option("sqlalchemy.url"),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def cevrimici_calistir() -> None:
    """Veritabanina baglanarak migration uygula."""
    baglanti_motoru = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with baglanti_motoru.connect() as baglanti:
        context.configure(
            connection=baglanti,
            target_metadata=target_metadata,
            compare_type=True,
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    cevrimdisi_calistir()
else:
    cevrimici_calistir()
