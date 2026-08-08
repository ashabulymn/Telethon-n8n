# Telethon-n8n

Minimal Telethon MTProto bridge for n8n.

## What it provides

- **Telethon** node: Send Message, Forward Message
- **Telethon Trigger**: poll new Telegram messages
- Python Telethon runs in a small Docker service.
- n8n communicates with it over HTTP.

## 1. Start bridge

```bash
git clone https://github.com/ashabulymn/Telethon-n8n
cd Telethon-n8n
cp .env.example .env
nano .env
docker compose up -d --build
```

Generate a session once:

```bash
docker compose run --rm telethon-bridge python /app/session.py
```

Copy the printed `SESSION STRING` into `.env` as `TELEGRAM_SESSION`, then:

```bash
docker compose up -d
```

## 2. Install into n8n

Copy/clone this repository into the n8n host and install the package into the n8n environment:

```bash
npm install /path/to/Telethon-n8n
```

Restart n8n.

In n8n create credential **Telethon Bridge**:
- Bridge URL: `http://telethon-bridge:8080` when both containers share a Docker network.
- API Key: same as `BRIDGE_API_KEY`.

If the n8n container is on a different Docker network, connect it to the bridge network or use the host address.

## Important

This project intentionally does not implement the full Telethon API. It is only the minimal bridge for the user's n8n workflow.
