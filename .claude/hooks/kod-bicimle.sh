#!/usr/bin/env bash
# PostToolUse (Edit|Write) — yalnizca duzenlenen DOSYAYA formatter + linter uygular.
# Tum repoyu taramaz. Arac kurulu degilse sessizce gecer; hook gelistirmeyi durdurmaz.
set -uo pipefail
cd "${CLAUDE_PROJECT_DIR:-.}" || exit 0

command -v jq >/dev/null 2>&1 || { echo "kod-bicimle: jq bulunamadi, bicimlendirme atlandi (brew install jq)" >&2; exit 0; }

dosya=$(jq -r '.tool_input.file_path // empty' 2>/dev/null)
[ -z "$dosya" ] && exit 0
[ -f "$dosya" ] || exit 0

case "$dosya" in
  */alembic/versions/*) exit 0 ;;   # uretilen migration'a dokunma
esac

case "$dosya" in
  *.py)
    ruff="api/.venv/bin/ruff"
    [ -x "$ruff" ] || ruff=$(command -v ruff 2>/dev/null || true)
    [ -n "$ruff" ] || exit 0
    "$ruff" format -q "$dosya" 2>/dev/null
    if ! "$ruff" check --fix -q "$dosya" 2>&1; then
      echo "ruff: $dosya icinde otomatik duzeltilemeyen sorun var. Yukaridaki kurallari elle duzelt." >&2
    fi
    ;;
  *.ts|*.tsx|*.js|*.jsx|*.css|*.json)
    pret="web/node_modules/.bin/prettier"
    esl="web/node_modules/.bin/eslint"
    [ -x "$pret" ] && "$pret" --write --log-level warn "$dosya" >/dev/null 2>&1
    if [ -x "$esl" ]; then
      if ! "$esl" --fix "$dosya" 2>&1; then
        echo "eslint: $dosya icinde otomatik duzeltilemeyen sorun var. Yukaridaki kurallari elle duzelt." >&2
      fi
    fi
    ;;
esac
exit 0
