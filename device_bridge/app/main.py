from fastapi import FastAPI
from pydantic import BaseModel
import httpx

app = FastAPI(title="device-bridge")

class Command(BaseModel):
    device_id: int
    command: dict

@app.post("/send_command")
async def send_command(c: Command):
    # lookup device callback via core API (simple)
    core = "http://core:8000"
    r = await httpx.AsyncClient().get(f"{core}/devices/")
    devices = r.json()
    d = next((x for x in devices if x["id"] == c.device_id), None)
    if not d or not d.get("callback_url"):
        return {"error":"no callback"}
    async with httpx.AsyncClient(timeout=3.0) as client:
        resp = await client.post(d["callback_url"], json=c.command)
        return {"status": resp.status_code, "body": resp.text}
