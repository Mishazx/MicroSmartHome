from fastapi import FastAPI
from .manager import PluginManager
from .api import router as api_router

manager = PluginManager()

app = FastAPI(title="plugin-host")
app.include_router(api_router)

@app.on_event("startup")
async def startup():
    await manager.start()

@app.on_event("shutdown")
async def shutdown():
    await manager.stop()
