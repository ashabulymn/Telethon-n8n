import os
from contextlib import asynccontextmanager

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel
from telethon import TelegramClient, events
from telethon.sessions import StringSession

load_dotenv()
API_ID = int(os.environ["TELEGRAM_API_ID"])
API_HASH = os.environ["TELEGRAM_API_HASH"]
SESSION = os.environ.get("TELEGRAM_SESSION", "")
API_KEY = os.environ.get("BRIDGE_API_KEY", "")
N8N_WEBHOOK_URL = os.environ.get("N8N_WEBHOOK_URL", "").strip()
WEBHOOK_SECRET = os.environ.get("WEBHOOK_SECRET", "").strip()
client = TelegramClient(StringSession(SESSION), API_ID, API_HASH)

def auth(key):
    if API_KEY and key != API_KEY:
        raise HTTPException(401, "Invalid API key")

async def telegram_event_handler(event):
    if not N8N_WEBHOOK_URL:
        return
    payload = {
        "message_id": event.id,
        "chat_id": getattr(event.chat, "id", None),
        "chat": getattr(event.chat, "username", None) or getattr(event.chat, "title", None),
        "sender_id": getattr(event.sender, "id", None),
        "text": event.raw_text or "",
        "date": event.date.isoformat() if event.date else None,
    }
    headers = {"Content-Type": "application/json"}
    if WEBHOOK_SECRET:
        headers["X-Webhook-Secret"] = WEBHOOK_SECRET
    try:
        async with httpx.AsyncClient(timeout=20) as http:
            response = await http.post(N8N_WEBHOOK_URL, json=payload, headers=headers)
            response.raise_for_status()
    except Exception as exc:
        print(f"Webhook delivery failed: {exc}")

client.add_event_handler(telegram_event_handler, events.NewMessage())

@asynccontextmanager
async def lifespan(app):
    if not SESSION:
        raise RuntimeError("TELEGRAM_SESSION is empty. Generate a StringSession first.")
    await client.start()
    print("Telethon connected")
    yield
    await client.disconnect()

app = FastAPI(title="Telethon n8n Bridge", lifespan=lifespan)

class Send(BaseModel):
    chat: str
    message: str

class Forward(BaseModel):
    source_chat: str
    message_id: int
    target_chat: str

@app.get("/health")
async def health(x_api_key: str | None = Header(default=None)):
    auth(x_api_key)
    return {"ok": True, "connected": client.is_connected()}

@app.post("/send")
async def send(data: Send, x_api_key: str | None = Header(default=None)):
    auth(x_api_key)
    message = await client.send_message(data.chat, data.message)
    return {"ok": True, "message_id": message.id, "chat": data.chat}

@app.post("/forward")
async def forward(data: Forward, x_api_key: str | None = Header(default=None)):
    auth(x_api_key)
    message = await client.forward_messages(data.target_chat, data.message_id, from_peer=data.source_chat)
    message_id = message[0].id if isinstance(message, list) else message.id
    return {"ok": True, "message_id": message_id, "chat": data.target_chat}
