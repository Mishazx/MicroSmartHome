import aioredis
import asyncio
import os
import json

REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")
PLUGIN_NAME = "inproc_logger"

async def run():
    r = await aioredis.from_url(REDIS_URL)
    pubsub = r.pubsub()
    await pubsub.subscribe(f"plugin:{PLUGIN_NAME}")
    print("inproc_logger subscribed")
    while True:
        msg = await pubsub.get_message(ignore_subscribe_messages=True, timeout=1.0)
        if msg:
            data = json.loads(msg["data"])
            print("inproc_logger event:", data)
        await asyncio.sleep(0.1)

if __name__ == "__main__":
    asyncio.run(run())
