import os, json, asyncio
from pathlib import Path
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel
from telethon import TelegramClient
from telethon.sessions import StringSession
from dotenv import load_dotenv

load_dotenv()
API_ID=int(os.environ["TELEGRAM_API_ID"])
API_HASH=os.environ["TELEGRAM_API_HASH"]
SESSION=os.environ.get("TELEGRAM_SESSION","")
API_KEY=os.environ.get("BRIDGE_API_KEY","")
STATE=Path(os.environ.get("STATE_FILE","/data/state.json"))
client=TelegramClient(StringSession(SESSION), API_ID, API_HASH)
app=FastAPI(title="Telethon n8n Bridge")
lock=asyncio.Lock()

def auth(x_api_key):
    if API_KEY and x_api_key != API_KEY: raise HTTPException(401,"Invalid API key")

async def start():
    await client.start()
    if SESSION == "":
        print("TELEGRAM_SESSION is empty. Interactive login is not supported in this container.")
        print("Generate a session once with: python -m bridge.session")
asyncio.get_event_loop().create_task(start())

class Send(BaseModel):
    chat: str
    message: str
class Forward(BaseModel):
    source_chat: str
    message_id: int
    target_chat: str

@app.get("/health")
async def health(x_api_key: str|None=Header(default=None)):
    auth(x_api_key)
    return {"ok": True, "connected": client.is_connected()}

@app.post("/send")
async def send(data: Send, x_api_key: str|None=Header(default=None)):
    auth(x_api_key)
    async with lock:
        m=await client.send_message(data.chat, data.message)
    return {"ok":True,"message_id":m.id,"chat":data.chat}

@app.post("/forward")
async def forward(data: Forward, x_api_key: str|None=Header(default=None)):
    auth(x_api_key)
    async with lock:
        m=await client.forward_messages(data.target_chat, data.message_id, from_peer=data.source_chat)
    mid=m[0].id if isinstance(m,list) else m.id
    return {"ok":True,"message_id":mid,"chat":data.target_chat}

@app.get("/updates")
async def updates(chat: str="", limit: int=20, x_api_key: str|None=Header(default=None)):
    auth(x_api_key)
    state={"last_id":0}
    if STATE.exists():
        try: state.update(json.loads(STATE.read_text()))
        except: pass
    entity=chat or None
    messages=[]
    async for m in client.iter_messages(entity, limit=limit, min_id=state["last_id"], reverse=True):
        messages.append({
            "message_id":m.id,
            "chat_id":getattr(m.chat,"id",None),
            "chat":getattr(m.chat,"username",None) or getattr(m.chat,"title",None),
            "sender_id":getattr(m.sender,"id",None),
            "text":m.message or "",
            "date":m.date.isoformat() if m.date else None
        })
    if messages:
        state["last_id"]=max(x["message_id"] for x in messages)
        STATE.parent.mkdir(parents=True,exist_ok=True)
        STATE.write_text(json.dumps(state))
    return {"messages":messages}
