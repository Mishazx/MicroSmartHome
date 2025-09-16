import os
import json
import redis.asyncio as aioredis
REDIS_URL = os.getenv("REDIS_URL")
redis = None

async def get_redis():
    global redis
    if not redis:
        redis = await aioredis.from_url(REDIS_URL)
    return redis

async def publish_event(channel, payload):
    r = await get_redis()
    await r.publish(channel, json.dumps(payload))
