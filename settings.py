"""
Dynamic Settings Manager - stores admins, force_sub channels, and db_channel in PostgreSQL.
This allows runtime changes without restarting the bot.
"""
from sqlalchemy import Column, BigInteger, String, Text, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import scoped_session, sessionmaker
import threading

from config import DB_URI, OWNER

engine = create_engine(DB_URI, client_encoding="utf8")
SettingsBase = declarative_base()

# FIX: Bind metadata to engine BEFORE creating tables
SettingsBase.metadata.bind = engine

SettingsSession = scoped_session(sessionmaker(bind=engine, autoflush=False))

LOCK = threading.RLock()


class BotSettings(SettingsBase):
    __tablename__ = "bot_settings"
    key = Column(String(100), primary_key=True)
    value = Column(Text, default="")

    def __init__(self, key, value=""):
        self.key = key
        self.value = value


# FIX: Create table after binding engine
BotSettings.__table__.create(bind=engine, checkfirst=True)


def get_value(key: str) -> str:
    try:
        row = SettingsSession.query(BotSettings).get(key)
        return row.value if row else ""
    finally:
        SettingsSession.close()


def set_value(key: str, value: str):
    with LOCK:
        row = SettingsSession.query(BotSettings).get(key)
        if not row:
            row = BotSettings(key, value)
            SettingsSession.add(row)
        else:
            row.value = value
        SettingsSession.commit()


def get_admins() -> list:
    """Return list of admin user IDs."""
    raw = get_value("admins")
    if raw:
        return [int(x.strip()) for x in raw.split(",") if x.strip().isdigit()]
    # Fallback to config ADMINS
    from config import ADMINS
    return list(ADMINS)


def set_admins(admin_list: list):
    set_value("admins", ",".join(str(x) for x in admin_list))


def add_admin(user_id: int):
    admins = get_admins()
    if user_id not in admins:
        admins.append(user_id)
        set_admins(admins)
        return True
    return False


def remove_admin(user_id: int) -> bool:
    admins = get_admins()
    if user_id in admins and user_id != int(OWNER):
        admins.remove(user_id)
        set_admins(admins)
        return True
    return False


def get_force_sub_channels() -> list:
    """Return list of force sub channel IDs (unlimited)."""
    raw = get_value("force_sub_channels")
    if raw:
        return [int(x.strip()) for x in raw.split(",") if x.strip().lstrip("-").isdigit()]
    # Fallback to config
    from config import FORCE_SUB_CHANNEL, FORCE_SUB_GROUP
    result = []
    if FORCE_SUB_CHANNEL:
        result.append(FORCE_SUB_CHANNEL)
    if FORCE_SUB_GROUP:
        result.append(FORCE_SUB_GROUP)
    return result


def set_force_sub_channels(channel_list: list):
    set_value("force_sub_channels", ",".join(str(x) for x in channel_list))


def add_force_sub_channel(channel_id: int):
    channels = get_force_sub_channels()
    if channel_id not in channels:
        channels.append(channel_id)
        set_force_sub_channels(channels)
        return True
    return False


def remove_force_sub_channel(channel_id: int) -> bool:
    channels = get_force_sub_channels()
    if channel_id in channels:
        channels.remove(channel_id)
        set_force_sub_channels(channels)
        return True
    return False


def get_db_channel() -> int:
    """Return the database channel ID."""
    raw = get_value("db_channel")
    if raw and raw.lstrip("-").isdigit():
        return int(raw)
    from config import CHANNEL_ID
    return CHANNEL_ID


def set_db_channel(channel_id: int):
    set_value("db_channel", str(channel_id))
