#!/usr/bin/env bash
# PreToolUse (Bash) — yalnizca "git commit" komutlarinda uc TDD alaninin birim
# testlerini kosar; kirikse commit'i engeller (cikis kodu 2).
#
# NEDEN BURADA FILTRELIYORUZ: settings.json'daki `if: "Bash(git commit *)"`
# alani bu surumde hook'u filtrelemedi — script HER Bash cagrisinda kostu ve
# testler kirmiziyken her komutu blokladi. Bu, kirmizi-yesil-refactor dongusunu
# imkansiz kilar. Filtre artik script'in kendi icinde; `if` calissa da calismasa
# da dogru davranir.
#
# Kapsam kasten dar: tests/birim/ (durum makinesi, yetki, risk skoru).
# DB'ye baglanan test buraya girmez; yavas hook gelistirmeyi oldurur.
set -uo pipefail
cd "${CLAUDE_PROJECT_DIR:-.}" || exit 0

# ── Bu bir git commit mi? Degilse hic karisma. ───────────────────────────
command -v jq >/dev/null 2>&1 || exit 0
komut=$(jq -r '.tool_input.command // empty' 2>/dev/null)

# Duz alt dize aramasi YETMEZ: echo "... git commit ..." gibi bir metin de eslesir.
# Ayraclari satir basina cevirip komutun BASINDA git commit ariyoruz, boylece
# yalnizca gercek bir cagri yakalanir.
printf '%s\n' "$komut" \
  | tr ';&|()' '\n\n\n\n\n\n' \
  | grep -Eq '^[[:space:]]*git[[:space:]]+commit([[:space:]]|$)' || exit 0

# ── Testleri kosacak yolu bul ────────────────────────────────────────────
if [ -x api/.venv/bin/pytest ]; then
  cikti=$(cd api && .venv/bin/pytest tests/birim -q --no-header -p no:cacheprovider 2>&1); kod=$?
elif [ -n "$(docker compose ps -q api 2>/dev/null)" ]; then
  cikti=$(docker compose exec -T api pytest tests/birim -q --no-header -p no:cacheprovider 2>&1); kod=$?
else
  echo "commit-oncesi-test: ne api/.venv ne de ayakta api konteyneri var, testler kosulmadi." >&2
  echo "  Kurulum: make kurulum   veya   make up" >&2
  exit 0
fi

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
