#!/usr/bin/env bash
# PreToolUse (Edit|Write) — alembic/versions/ altina elle yazmayi insana sorar.
# Engellemez, "ask" doner: bazen merge migration'i elle duzeltmek gerekir.
set -uo pipefail

command -v jq >/dev/null 2>&1 || exit 0

dosya=$(jq -r '.tool_input.file_path // empty' 2>/dev/null)
case "$dosya" in
  */alembic/versions/*) ;;
  *) exit 0 ;;
esac

jq -n --arg d "$dosya" '{
  hookSpecificOutput: {
    hookEventName: "PreToolUse",
    permissionDecision: "ask",
    permissionDecisionReason: ("Migration dosyasina elle yazmak uzeresin: " + $d +
      "\n\nKURAL: Migration elle yazilmaz, Alembic uretir.\n" +
      "  make revision m=\"kisa aciklama\"   -> yeni migration uret\n" +
      "  make migrate                        -> uygula\n\n" +
      "Uygulanmis bir migration duzenlenmez; yeni migration uretilir.\n" +
      "Istisna: alembic merge ciktisini duzeltmek. Oyleyse onayla.\n" +
      "Ayrinti: .claude/skills/migration-yazma/SKILL.md")
  }
}'
exit 0
