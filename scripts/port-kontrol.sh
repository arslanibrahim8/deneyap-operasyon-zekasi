#!/usr/bin/env bash
# make up oncesi host portu cakismasi denetimi.
# Proje zaten ayaktaysa portlari kendi konteynerlerimiz tutuyordur — atlanir.
set -uo pipefail
cd "$(dirname "$0")/.." || exit 0

[ -n "$(docker compose ps -q 2>/dev/null)" ] && exit 0   # zaten ayakta

[ -f .env ] && set -a && . ./.env 2>/dev/null && set +a

cakisan=0
denetle() {
  local port="$1" degisken="$2" servis="$3"
  local pid; pid=$(lsof -nP -iTCP:"$port" -sTCP:LISTEN -t 2>/dev/null | head -1)
  [ -z "$pid" ] && return 0
  local ad; ad=$(ps -p "$pid" -o comm= 2>/dev/null | sed 's|.*/||')
  echo "  ✗ $port ($servis) DOLU — tutan: ${ad:-bilinmiyor} (pid $pid)"
  echo "      cozum: .env icinde $degisken degerini bos bir porta al"
  cakisan=1
}

denetle "${POSTGRES_PORT:-15432}" POSTGRES_PORT "db"
denetle "${API_PORT:-18000}"      API_PORT      "api"
denetle "${WEB_PORT:-15173}"      WEB_PORT      "web"

if [ "$cakisan" -eq 1 ]; then
  echo ""
  echo "  Port cakismasi var. Docker bunu anlasilmaz bir hatayla bildirir,"
  echo "  bu yuzden once burada duruyoruz."
  echo ""
  exit 1
fi
exit 0
