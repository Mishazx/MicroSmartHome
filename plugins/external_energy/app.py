from fastapi import FastAPI
from pydantic import BaseModel
import httpx

app = FastAPI(title="external-energy-plugin")

class Event(BaseModel):
    type: str
    payload: dict

@app.post("/handle_event")
async def handle_event(e: Event):
    # simple reaction: if high load, request device_bridge to turn off device_id in payload
    if e.type == "high_load" and e.payload.get("device_id"):
        cmd = {"device_id": e.payload["device_id"], "command": {"action":"off"}}
        async with httpx.AsyncClient() as c:
            await c.post("http://device_bridge:8002/send_command", json=cmd)
        return {"acted": True}
    return {"acted": False}

@app.get("/health")
async def health():
    return {"status":"ok"}
