import os

from bot import Bot
from config import (
    API_HASH,
    APP_ID,
    DB_URI,
    FORCE_MSG,
    OWNER,
    PROTECT_CONTENT,
    START_MSG,
    TG_BOT_TOKEN,
)
from pyrogram import filters
from pyrogram.types import Message
import settings as db_settings


def is_admin_filter():
    async def func(_, __, message):
        if not message.from_user:
            return False
        admins = db_settings.get_admins()
        return message.from_user.id in admins
    return filters.create(func)


admin_f = is_admin_filter()


@Bot.on_message(filters.command("logs") & admin_f)
async def get_bot_logs(client: Bot, m: Message):
    from config import LOGGER
    bot_log_path = "logs.txt"
    if os.path.exists(bot_log_path):
        try:
            await m.reply_document(
                bot_log_path,
                quote=True,
                caption="Ini Logs Bot ini",
            )
        except Exception as e:
            os.remove(bot_log_path)
            LOGGER(__name__).warning(e)
    elif not os.path.exists(bot_log_path):
        await m.reply_text("❌ Tidak ada log yang ditemukan!")


@Bot.on_message(filters.command("vars") & admin_f)
async def varsFunc(client: Bot, message: Message):
    from config import HEROKU_API_KEY, HEROKU_APP_NAME
    Man = await message.reply_text("Tunggu Sebentar...")

    admins = db_settings.get_admins()
    force_channels = db_settings.get_force_sub_channels()
    db_channel = db_settings.get_db_channel()

    text = f"""CONFIG VARS @{client.username}
APP_ID = {APP_ID}
API_HASH = {API_HASH}
TG_BOT_TOKEN = {TG_BOT_TOKEN}
DATABASE_URL = {DB_URI}
OWNER = {OWNER}
ADMINS (dynamic) = {admins}
CUSTOM VARS
CHANNEL_ID (dynamic) = {db_channel}
FORCE_SUB_CHANNELS (dynamic) = {force_channels}
PROTECT_CONTENT = {PROTECT_CONTENT}
START_MSG = {START_MSG}
FORCE_MSG = {FORCE_MSG}
HEROKU CONFIGVARS
HEROKU_APP_NAME = {HEROKU_APP_NAME}
HEROKU_API_KEY = {HEROKU_API_KEY}
    """
    await Man.edit_text(text)
