import os
import socket

import dotenv
import heroku3
import urllib3
from bot import Bot
from config import HEROKU_API_KEY, HEROKU_APP_NAME
from pyrogram import filters
from pyrogram.types import Message
import settings as db_settings

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
if HEROKU_APP_NAME is not None and HEROKU_API_KEY is not None:
    Heroku = heroku3.from_key(HEROKU_API_KEY)
    HAPP = Heroku.app(HEROKU_APP_NAME)
    heroku_config = HAPP.config()
else:
    HAPP = None


def is_admin_filter():
    async def func(_, __, message):
        if not message.from_user:
            return False
        admins = db_settings.get_admins()
        return message.from_user.id in admins
    return filters.create(func)


admin_f = is_admin_filter()


async def is_heroku():
    return "heroku" in socket.getfqdn()


@Bot.on_message(filters.command("getvar") & admin_f)
async def varget_(client: Bot, message: Message):
    if len(message.command) != 2:
        return await message.reply_text("Usage:\n/getvar [Var Name]")
    check_var = message.text.split(None, 2)[1]
    if await is_heroku():
        if HAPP is None:
            return await message.reply_text(
                "Pastikan HEROKU_API_KEY dan HEROKU_APP_NAME anda dikonfigurasi dengan benar"
            )
        heroku_config = HAPP.config()
        if check_var in heroku_config:
            return await message.reply_text(f"{check_var}: {heroku_config[check_var]}")
        else:
            return await message.reply_text(f"Tidak dapat menemukan var {check_var}")
    else:
        path = dotenv.find_dotenv("config.env")
        if not path:
            return await message.reply_text(".env file not found.")
        output = dotenv.get_key(path, check_var)
        if not output:
            await message.reply_text(f"Tidak dapat menemukan var {check_var}")
        else:
            return await message.reply_text(f"{check_var}: {str(output)}")


@Bot.on_message(filters.command("delvar") & admin_f)
async def vardel_(client: Bot, message: Message):
    if len(message.command) != 2:
        return await message.reply_text("Usage:\n/delvar [Var Name]")
    check_var = message.text.split(None, 2)[1]
    if await is_heroku():
        if HAPP is None:
            return await message.reply_text(
                "Pastikan HEROKU_API_KEY dan HEROKU_APP_NAME anda dikonfigurasi dengan benar"
            )
        heroku_config = HAPP.config()
        if check_var in heroku_config:
            await message.reply_text(f"Berhasil Menghapus var {check_var}")
            del heroku_config[check_var]
        else:
            return await message.reply_text(f"Tidak dapat menemukan var {check_var}")
    else:
        path = dotenv.find_dotenv("config.env")
        if not path:
            return await message.reply_text(".env file not found.")
        output = dotenv.unset_key(path, check_var)
        if not output[0]:
            return await message.reply_text(f"Tidak dapat menemukan var {check_var}")
        else:
            await message.reply_text(f"Berhasil Menghapus var {check_var}")
            os.system(f"kill -9 {os.getpid()} && bash start")


@Bot.on_message(filters.command("setvar") & admin_f)
async def set_var(client: Bot, message: Message):
    if len(message.command) < 3:
        return await message.reply_text("Usage:\n/setvar [Var Name] [Var Value]")
    to_set = message.text.split(None, 2)[1].strip()
    value = message.text.split(None, 2)[2].strip()
    if await is_heroku():
        if HAPP is None:
            return await message.reply_text(
                "Pastikan HEROKU_API_KEY dan HEROKU_APP_NAME anda dikonfigurasi dengan benar"
            )
        heroku_config = HAPP.config()
        if to_set in heroku_config:
            await message.reply_text(f"Berhasil Mengubah var {to_set} menjadi {value}")
        else:
            await message.reply_text(f"Berhasil Menambahkan var {to_set} menjadi {value}")
        heroku_config[to_set] = value
    else:
        path = dotenv.find_dotenv("config.env")
        if not path:
            return await message.reply_text(".env file not found.")
        dotenv.set_key(path, to_set, value)
        if dotenv.get_key(path, to_set):
            await message.reply_text(f"Berhasil Mengubah var {to_set} menjadi {value}")
        else:
            await message.reply_text(f"Berhasil Menambahkan var {to_set} menjadi {value}")
        os.system(f"kill -9 {os.getpid()} && bash start")
