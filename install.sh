#!/usr/bin/env bash
set -euo pipefail
DIR="${TELETHON_N8N_DIR:-$HOME/telethon-n8n}"
mkdir -p "$DIR"
cd "$DIR"
if [ ! -f .env ]; then
  cp .env.example .env
  echo "Created $DIR/.env"
  echo "Edit TELEGRAM_API_ID, TELEGRAM_API_HASH and BRIDGE_API_KEY first."
fi
docker compose up -d --build
echo
echo "Telethon bridge started."
echo "Edit: $DIR/.env"
echo "Health: http://127.0.0.1:8080/health"
echo
echo "n8n install:"
echo "  npm install /path/to/Telethon-n8n"
