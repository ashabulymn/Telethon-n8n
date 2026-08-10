# Telethon-n8n v1.0.0

Minimal Telethon MTProto bridge and n8n community node for the workflow:

`n8n → Telethon → Telegram` and `Telegram → Telethon → n8n webhook`.

## Included

- n8n **Telethon** node: Send Message and Forward Message.
- Python Telethon bridge in Docker.
- Persistent Telegram StringSession.
- API-key authentication between n8n and the bridge.
- Realtime Telegram NewMessage → n8n webhook delivery.
- Docker/Dokploy-friendly internal network configuration.

The package intentionally does not expose the full Telethon API.

## Deploy bridge on Dokploy

Create a Compose service from this repository, branch `main`, using `docker-compose.yml`.

Set these environment variables in Dokploy:

```env
TELEGRAM_API_ID=YOUR_API_ID
TELEGRAM_API_HASH=YOUR_API_HASH
TELEGRAM_SESSION=YOUR_STRING_SESSION
BRIDGE_API_KEY=YOUR_RANDOM_API_KEY
N8N_WEBHOOK_URL=https://YOUR-N8N-DOMAIN/webhook/telethon
WEBHOOK_SECRET=YOUR_WEBHOOK_SECRET
```

The Compose service uses the external `dokploy-network` and exposes port 8080 only inside that network. Do not publish port 8080 publicly.

## Generate the Telegram session

After the bridge image is deployed, run the session helper inside the bridge container:

```bash
docker exec -it telethon-bridge python /app/session.py
```

Copy the printed StringSession into `TELEGRAM_SESSION`, then redeploy.

## Install the n8n community node

Install this repository as a community node in the n8n environment:

```bash
mkdir -p /home/node/.n8n/custom
cd /home/node/.n8n/custom
npm install https://github.com/ashabulymn/Telethon-n8n.git
```

Restart n8n after installation.

Create the **Telethon Bridge** credential:

- Bridge URL: `http://telethon-bridge:8080`
- API Key: the same value as `BRIDGE_API_KEY`

n8n and the bridge must share `dokploy-network` (or another Docker network that provides the `telethon-bridge` hostname).

## Realtime workflow

Create an n8n Webhook node:

```text
POST /webhook/telethon
```

Set `N8N_WEBHOOK_URL` to its production URL. The bridge sends these fields:

```json
{
  "message_id": 123,
  "chat_id": 123456789,
  "chat": "username-or-title",
  "sender_id": 987654321,
  "text": "message text",
  "date": "2026-08-10T00:00:00+00:00"
}
```

If `WEBHOOK_SECRET` is set, validate the `X-Webhook-Secret` header in the n8n workflow.

## Node operations

**Telethon → Send Message**

- Operation: `Send Message`
- Chat: Telegram username/chat ID
- Message: n8n expression

**Telethon → Forward Message**

- Operation: `Forward Message`
- Source Chat
- Message ID
- Chat: destination chat

## Important

Use the n8n Webhook for realtime incoming Telegram messages. The old polling trigger is no longer packaged in v1.0.0.

## Version

`1.0.0`
