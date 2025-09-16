from fastapi import APIRouter, Depends, HTTPException
from ..schemas import DeviceCreate
from .. import crud, events
import httpx

router = APIRouter(prefix="/devices", tags=["devices"])

@router.post("/")
async def create_device(d: DeviceCreate):
    obj = d.dict()
    await crud.create_device(obj)
    return {"status":"ok"}

@router.get("/")
async def list_devices():
    return await crud.list_devices()

@router.post("/{device_id}/command")
async def send_command(device_id: int, command: dict):
    # lookup device
    items = await crud.list_devices()
    d = next((x for x in items if x["id"] == device_id), None)
    if not d or not d.get("callback_url"):
        return {"status":"error","message":"no callback"}
    async with httpx.AsyncClient(timeout=3.0) as client:
        resp = await client.post(d["callback_url"], json=command)
        content = None
        try:
            content = resp.json()
        except Exception:
            content = resp.text
        return {"status":"ok","result": {"code": resp.status_code, "body": content}}
