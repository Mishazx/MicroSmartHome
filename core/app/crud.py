from .db import database
from .models import Plugin, Device

async def create_plugin(obj):
    query = Plugin.__table__.insert().values(**obj)
    return await database.execute(query)

async def list_plugins():
    query = Plugin.__table__.select()
    return await database.fetch_all(query)

async def get_plugin_by_name(name):
    query = Plugin.__table__.select().where(Plugin.__table__.c.name == name)
    return await database.fetch_one(query)

async def create_device(obj):
    query = Device.__table__.insert().values(**obj)
    return await database.execute(query)

async def list_devices():
    query = Device.__table__.select()
    return await database.fetch_all(query)

async def set_plugin_enabled(name: str, enabled: bool):
    query = (
        Plugin.__table__
        .update()
        .where(Plugin.__table__.c.name == name)
        .values(enabled=enabled)
        .returning(*Plugin.__table__.c)
    )
    return await database.fetch_one(query)
