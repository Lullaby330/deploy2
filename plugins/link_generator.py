from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message

from bot import Bot
from helper_func import encode, get_message_id
import settings as db_settings


def is_admin_filter():
    async def func(_, __, message):
        if not message.from_user:
            return False
        admins = db_settings.get_admins()
        return message.from_user.id in admins
    return filters.create(func)


admin_f = is_admin_filter()


@Bot.on_message(filters.private & admin_f & filters.command("batch"))
async def batch(client: Client, message: Message):
    while True:
        try:
            first_message = await client.ask(
                text="Silahkan Forward Pesan/File Pertama dari Channel DataBase. (Forward with Qoute)\n\nor kirim Link Postingan dari Channel Database",
                chat_id=message.from_user.id,
                filters=(filters.forwarded | (filters.text & ~filters.forwarded)),
                timeout=60,
            )
        except BaseException:
            return
        f_msg_id = await get_message_id(client, first_message)
        if f_msg_id:
            break
        await first_message.reply(
            "❌ ERROR\n\nPostingan yang Diforward ini bukan dari Channel Database saya",
            quote=True,
        )
        continue

    while True:
        try:
            second_message = await client.ask(
                text="Silahkan Forward Pesan/File Terakhir dari Channel DataBase. (Forward with Qoute)\n\nor kirim Link Postingan dari Channel Database",
                chat_id=message.from_user.id,
                filters=(filters.forwarded | (filters.text & ~filters.forwarded)),
                timeout=60,
            )
        except BaseException:
            return
        s_msg_id = await get_message_id(client, second_message)
        if s_msg_id:
            break
        await second_message.reply(
            "❌ ERROR\n\nPostingan yang Diforward ini bukan dari Channel Database saya",
            quote=True,
        )
        continue

    string = f"get-{f_msg_id * abs(client.db_channel.id)}-{s_msg_id * abs(client.db_channel.id)}"
    base64_string = await encode(string)
    link = f"https://t.me/{client.username}?start={base64_string}"
    reply_markup = InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(
                    "🔁 Share Link", url=f"https://telegram.me/share/url?url={link}"
                )
            ]
        ]
    )
    await second_message.reply_text(
        f"Link Sharing File Berhasil Di Buat:\n\n{link}",
        quote=True,
        reply_markup=reply_markup,
    )


@Bot.on_message(filters.private & admin_f & filters.command("genlink"))
async def link_generator(client: Client, message: Message):
    while True:
        try:
            channel_message = await client.ask(
                text="Silahkan Forward Pesan dari Channel DataBase. (Forward with Qoute)\n\nor kirim Link Postingan dari Channel Database",
                chat_id=message.from_user.id,
                filters=(filters.forwarded | (filters.text & ~filters.forwarded)),
                timeout=60,
            )
        except BaseException:
            return
        msg_id = await get_message_id(client, channel_message)
        if msg_id:
            break
        await channel_message.reply(
            "❌ ERROR\n\nPostingan yang Diforward ini bukan dari Channel Database saya",
            quote=True,
        )
        continue

    base64_string = await encode(f"get-{msg_id * abs(client.db_channel.id)}")
    link = f"https://t.me/{client.username}?start={base64_string}"
    reply_markup = InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(
                    "🔁 Share Link", url=f"https://telegram.me/share/url?url={link}"
                )
            ]
        ]
    )
    await channel_message.reply_text(
        f"Link Sharing File Berhasil Di Buat:\n\n{link}",
        quote=True,
        reply_markup=reply_markup,
    )
