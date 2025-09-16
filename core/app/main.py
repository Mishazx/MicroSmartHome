import asyncio
from fastapi import FastAPI
from .db import database, engine, metadata
from .api import devices, plugins
from .admin import init_admin
from .plugin_manager import PluginManager
import os

app = FastAPI(title="smart-home-core")
app.include_router(devices.router)
app.include_router(plugins.router)
init_admin(app)
manager = PluginManager()

@app.on_event("startup")
async def startup():
    metadata.create_all(engine)
    await database.connect()
    await manager.start()
    # create dev admin user placeholder via env (sqladmin uses DB schema, auth can be extended)

@app.on_event("shutdown")
async def shutdown():
    await database.disconnect()
    await manager.stop()
