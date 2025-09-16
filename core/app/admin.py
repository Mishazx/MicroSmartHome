from sqladmin import Admin, ModelView
from fastapi import FastAPI
from .db import engine
from .models import Plugin, Device


class PluginAdmin(ModelView, model=Plugin):
    column_list = [Plugin.id, Plugin.name, Plugin.type, Plugin.enabled, Plugin.created_at]
    form_columns = [Plugin.name, Plugin.type, Plugin.module, Plugin.url, Plugin.enabled, Plugin.config]


class DeviceAdmin(ModelView, model=Device):
    column_list = [Device.id, Device.name, Device.callback_url]
    form_columns = [Device.name, Device.callback_url, Device.meta]


def init_admin(app: FastAPI):
    admin = Admin(app, engine)
    admin.add_view(PluginAdmin)
    admin.add_view(DeviceAdmin)
