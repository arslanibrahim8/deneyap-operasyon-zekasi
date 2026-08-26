#!/usr/bin/env bash
# SessionStart — oturum acilisinda kisa durum ozeti. 10 satiri gecmez.
# Hizli olmak zorunda: docker compose ps (~570ms) yerine /dev/tcp port kontrolu (~15ms).
set -uo pipefail
cd "${CLAUDE_PROJECT_DIR:-.}" || exit 0

port_acik() { (exec 3<>/dev/tcp/127.0.0.1/"$1") 2>/dev/null && exec 3<&- && return 0 || return 1; }

dal=$(git branch --show-current 2>/dev/null || echo "-")
son=$(git log -1 --format='%h %s' 2>/dev/null | cut -c1-58 || echo "henuz commit yok")
kirli=$(git status --porcelain 2>/dev/null | wc -l | tr -d ' ')

ayakta=""
port_acik 5432 && ayakta+="db "
port_acik 8000 && ayakta+="api "
port_acik 5173 && ayakta+="web "
[ -z "$ayakta" ] && ayakta="hicbiri (make up)"

rapor=".claude/durum/son-madde-raporu.txt"
if [ -f "$rapor" ]; then
  skor=$(head -1 "$rapor" | tr -d '\n')
  yas=$(( ( $(date +%s) - $(stat -f %m "$rapor" 2>/dev/null || stat -c %Y "$rapor" 2>/dev/null || echo 0) ) / 3600 ))
  madde="$skor (${yas} saat once olculdu)"
else
  madde="henuz olculmedi -> /madde-kontrol"
fi

echo "DENEYAP Operasyon Zekasi | dal: $dal | commit bekleyen: $kirli dosya"
echo "Son commit : $son"
echo "Madde durumu: $madde"
echo "Ayakta      : $ayakta"
echo "Kapsam kilidi: alti zorunlu madde disina cikma. Fikir -> docs/iyi-olurdu.md"
exit 0
