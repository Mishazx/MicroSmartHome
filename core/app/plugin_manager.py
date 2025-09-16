import asyncio
import os
import json
import subprocess
from typing import Dict, Any

import httpx
import redis.asyncio as redis
from pydantic import BaseModel


PLUGIN_TIMEOUT = int(os.getenv("PLUGIN_TIMEOUT", "3"))
REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")


class PluginSpec(BaseModel):
    name: str
    type: str
    module: str | None = None
    url: str | None = None
    enabled: bool = True


class PluginManager:
    def __init__(self) -> None:
        self.processes: Dict[str, Any] = {}
        self.redis = None
        self.running = False

    async def start(self) -> None:
        self.redis = await redis.from_url(REDIS_URL)
        self.running = True
        asyncio.create_task(self._subscriber())

    async def stop(self) -> None:
        self.running = False
        for p in list(self.processes.values()):
            if hasattr(p, "terminate"):
                p.terminate()

    async def _subscriber(self) -> None:
        pubsub = self.redis.pubsub()
        await pubsub.subscribe("plugins")
        while self.running:
            msg = await pubsub.get_message(ignore_subscribe_messages=True, timeout=1.0)
            if msg:
                data = json.loads(msg["data"])
                await self.handle_event(data)
            await asyncio.sleep(0.1)

    async def handle_event(self, data: Dict[str, Any]) -> None:
        ev = data.get("event")
        if ev == "registered":
            plugin = PluginSpec(**data["plugin"])
            if plugin.enabled:
                await self.launch_plugin(plugin)
        elif ev == "enabled":
            name = data.get("plugin", {}).get("name")
            if name and name not in self.processes:
                # fetch plugin spec from core itself
                core_url = os.getenv("CORE_URL", "http://core:8000")
                async with httpx.AsyncClient() as c:
                    r = await c.get(f"{core_url}/plugins/")
                    items = r.json()
                    for p in items:
                        if p["name"] == name:
                            await self.launch_plugin(PluginSpec(**p))
                            break
        elif ev == "disabled":
            name = data.get("plugin", {}).get("name")
            if name and name in self.processes:
                proc = self.processes.pop(name)
                if hasattr(proc, "terminate"):
                    proc.terminate()

    async def launch_plugin(self, spec: PluginSpec) -> None:
        if spec.type == "inproc" and spec.module:
            path = f"/plugins/{spec.module}"
            proc = subprocess.Popen(["python", path], cwd="/")
            self.processes[spec.name] = proc
        elif spec.type == "external" and spec.url:
            # external managed outside
            self.processes[spec.name] = spec.url

