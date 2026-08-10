#!/usr/bin/env bash
set -euo pipefail

REPO="https://github.com/ashabulymn/Telethon-n8n.git"
DIR="${TELETHON_N8N_DIR:-$HOME/telethon-n8n}"

if ! command -v docker >/dev/null 2>&1; then
  echo "Docker is required."
  exit 1
fi

if [ ! -d "$DIR/.git" ]; then
  mkdir -p "$(dirname "$DIR")"
  git clone "$REPO" "$DIR"
else
  git -C "$DIR" pull --ff-only
fi

cd "$DIR"

if [ ! -f .env ]; then
  cp .env.example .env
  echo "Created $DIR/.env"
  echo "Edit TELEGRAM_API_ID, TELEGRAM_API_HASH, TELEGRAM_SESSION, BRIDGE_API_KEY, N8N_WEBHOOK_URL and WEBHOOK_SECRET."
  exit 0
fi

docker compose up -d --build

echo
echo "Telethon bridge is running."
echo "Config: $DIR/.env"
echo "Internal bridge URL for n8n: http://telethon-bridge:8080"
echo "Generate a session with: docker exec -it telethon-bridge python /app/session.py"
