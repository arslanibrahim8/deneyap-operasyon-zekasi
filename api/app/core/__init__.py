"""Cekirdek altyapi: ayarlar, kimlik dogrulama, parola, maskeleme.

Buraya ne girer:
  config.py     — .env okuyan Pydantic Settings
  guvenlik.py   — JWT uretme/dogrulama, argon2 parola
  maskeleme.py  — TC kimlik, telefon, e-posta, IBAN maskeleme (yazma yolunda cagrilir)

Kural: maskeleme YAZMA aninda uygulanir. Ham kisisel veri diske hic yazilmaz.
Ayrinti: .claude/rules/30-guvenlik-kvkk.md
"""
