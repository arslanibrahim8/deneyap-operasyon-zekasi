#!/usr/bin/env bash
# PreToolUse (Bash, if: git commit) — uc TDD alaninin birim testlerini kosar, kirikse commit'i engeller.
# Kapsam kasten dar: tests/birim/ (durum makinesi, yetki, risk skoru). DB'ye baglanan test buraya girmez.
# Yavas hook gelistirmeyi oldurur; ekip hook'u kapatirsa koruma sifirlanir.
set -uo pipefail
cd "${CLAUDE_PROJECT_DIR:-.}" || exit 0

pytest="api/.venv/bin/pytest"
if [ ! -x "$pytest" ]; then
  echo "commit-oncesi-test: api/.venv yok, testler kosulmadi. Kurulum: make kurulum" >&2
  exit 0   # ortam kurulmamis olmasi commit'i engellemez
fi

cikti=$("$pytest" api/tests/birim -q --no-header -p no:cacheprovider 2>&1)
kod=$?

if [ $kod -eq 5 ]; then
  echo "commit-oncesi-test: api/tests/birim altinda hic test yok." >&2
  echo "  Durum makinesi, yetki ve risk skoru TDD zorunlu alanlar - testleri buraya yazilir." >&2
  exit 0   # henuz test yazilmamis olmasi commit'i engellemez
fi

if [ $kod -ne 0 ]; then
  echo "" >&2
  echo "COMMIT ENGELLENDI - birim testleri kirik." >&2
  echo "" >&2
  echo "$cikti" | tail -25 >&2
  echo "" >&2
  echo "Bu uc alan urunun dogruluk iddiasinin dayanagi: durum makinesi, yetki, risk skoru." >&2
  echo "Kirik testle commit atilmaz. Once duzelt:" >&2
  echo "  make test-hizli" >&2
  exit 2   # 2 = engelleyici hata
fi

exit 0
