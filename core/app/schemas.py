from pydantic import BaseModel, HttpUrl, Field
from typing import Optional, Dict

class PluginCreate(BaseModel):
    name: str
    type: str
    module: Optional[str] = None
    url: Optional[HttpUrl] = None
    enabled: Optional[bool] = True
    config: Dict = Field(default_factory=dict)

class DeviceCreate(BaseModel):
    name: str
    callback_url: Optional[HttpUrl] = None
    meta: Dict = Field(default_factory=dict)
