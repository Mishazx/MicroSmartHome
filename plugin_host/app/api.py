from fastapi import APIRouter
from pydantic import BaseModel
import httpx
import os
import json
import redis.asyncio as aioredis

router = APIRouter(prefix="/host", tags=["host"])

class CallPlugin(BaseModel):
    name: str
    payload: dict

@router.post("/call")
async def call_plugin(req: CallPlugin):
    # find plugin from core via HTTP
    core_url = os.getenv("CORE_URL", "http://core:8000")
    async with httpx.AsyncClient() as client:
        r = await client.get(f"{core_url}/plugins/")
        items = r.json()
    # naive: find by name
    for p in items:
        if p["name"] == req.name:
            if p["type"] == "external" and p.get("url"):
                async with httpx.AsyncClient(timeout=3.0) as c:
                    r2 = await c.post(f"{p['url'].rstrip('/')}/handle_event", json=req.payload)
                    return {"status": r2.status_code, "resp": r2.json()}
            else:
                # inproc: publish event to redis channel for plugin to read
                redis = await aioredis.from_url(os.getenv("REDIS_URL", "redis://redis:6379/0"))
                await redis.publish(f"plugin:{req.name}", json.dumps(req.payload))
                return {"status":"published"}
    return {"error":"plugin not found"}
