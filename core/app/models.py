from sqlalchemy.orm import declarative_base
from sqlalchemy import Column, Integer, String, Boolean, JSON, TIMESTAMP, func
from .db import metadata

# ORM models mapped on shared metadata
Base = declarative_base(metadata=metadata)


class Plugin(Base):
    __tablename__ = "plugins"

    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)
    type = Column(String, nullable=False)  # inproc|external
    module = Column(String, nullable=True)
    url = Column(String, nullable=True)
    enabled = Column(Boolean, default=True)
    config = Column(JSON, default={})
    created_at = Column(TIMESTAMP, server_default=func.now())


class Device(Base):
    __tablename__ = "devices"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    callback_url = Column(String, nullable=True)
    meta = Column(JSON, default={})
