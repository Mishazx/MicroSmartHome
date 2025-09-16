from fastapi import APIRouter, HTTPException, status
from fastapi.responses import JSONResponse
from ..schemas import PluginCreate
from .. import crud, events
import os
import httpx

router = APIRouter(prefix="/plugins", tags=["plugins"])

@router.post("/")
async def register_plugin(p: PluginCreate):
    obj = p.dict()
    exists = await crud.get_plugin_by_name(obj["name"])
    if exists:
        return JSONResponse(status_code=status.HTTP_409_CONFLICT, content={"status": "error", "message": "plugin already exists"})
    await crud.create_plugin(obj)
    await events.publish_event("plugins", {"event":"registered","plugin":obj})
    return {"status":"ok"}

@router.get("/")
async def list_plugins():
    return await crud.list_plugins()

@router.post("/{name}/enable")
async def enable_plugin(name: str):
    row = await crud.set_plugin_enabled(name, True)
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, content={"status": "error", "message": "plugin not found"})
    await events.publish_event("plugins", {"event":"enabled","plugin":{"name": name}})
    return {"status":"ok"}

@router.post("/{name}/disable")
async def disable_plugin(name: str):
    row = await crud.set_plugin_enabled(name, False)
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, content={"status": "error", "message": "plugin not found"})
    await events.publish_event("plugins", {"event":"disabled","plugin":{"name": name}})
    return {"status":"ok"}

class PluginEventModel(dict):
    pass

@router.post("/{name}/events")
async def send_plugin_event(name: str, event: dict):
    # find plugin
    items = await crud.list_plugins()
    p = next((x for x in items if x["name"] == name), None)
    if not p:
        return JSONResponse(status_code=status.HTTP_404_NOT_FOUND, content={"status":"error","message":"plugin not found"})
    if not p.get("enabled", True):
        return JSONResponse(status_code=status.HTTP_409_CONFLICT, content={"status":"error","message":"plugin disabled"})
    if p["type"] == "external" and p.get("url"):
        async with httpx.AsyncClient(timeout=3.0) as c:
            r = await c.post(f"{p['url'].rstrip('/')}/handle_event", json=event)
            # propagate status & json
            content = None
            try:
                content = r.json()
            except Exception:
                content = {"raw": await r.aread() if hasattr(r, 'aread') else r.text}
            return JSONResponse(status_code=r.status_code, content={"status":"ok","result": content})
    else:
        # inproc: publish to redis channel
        import redis.asyncio as aioredis, json as _json
        r = await aioredis.from_url(os.getenv("REDIS_URL", "redis://redis:6379/0"))
        await r.publish(f"plugin:{name}", _json.dumps(event))
        return {"status":"ok","result":"published"}
