import pyromod.listen
import sys

from pyrogram import Client, enums

from config import (
    API_HASH,
    APP_ID,
    LOGGER,
    OWNER,
    TG_BOT_TOKEN,
    TG_BOT_WORKERS,
)
import settings as db_settings


class Bot(Client):
    def __init__(self):
        super().__init__(
            name="Bot",
            api_hash=API_HASH,
            api_id=APP_ID,
            plugins={"root": "plugins"},
            workers=TG_BOT_WORKERS,
            bot_token=TG_BOT_TOKEN,
        )
        self.LOGGER = LOGGER
        self.invitelinks = {}  # Store invite links for all force sub channels

    async def start(self):
        try:
            await super().start()
            usr_bot_me = await self.get_me()
            self.username = usr_bot_me.username
            self.namebot = usr_bot_me.first_name
            self.LOGGER(__name__).info(
                f"TG_BOT_TOKEN detected!\n┌ First Name: {self.namebot}\n└ Username: @{self.username}\n——"
            )
        except Exception as a:
            self.LOGGER(__name__).warning(a)
            self.LOGGER(__name__).info(
                "Bot Berhenti. Gabung Group https://t.me/SharingUserbot untuk Bantuan"
            )
            sys.exit()

        # Setup force sub channels (unlimited from DB)
        force_channels = db_settings.get_force_sub_channels()
        if force_channels:
            for channel_id in force_channels:
                try:
                    info = await self.get_chat(channel_id)
                    link = info.invite_link
                    if not link:
                        await self.export_chat_invite_link(channel_id)
                        link = (await self.get_chat(channel_id)).invite_link
                    self.invitelinks[channel_id] = link
                    self.LOGGER(__name__).info(
                        f"Force Sub Channel detected!\n┌ Title: {info.title}\n└ Chat ID: {info.id}\n——"
                    )
                except Exception as a:
                    self.LOGGER(__name__).warning(a)
                    self.LOGGER(__name__).warning(
                        f"Bot tidak dapat Mengambil link invite dari Channel {channel_id}!"
                    )
            # For backward compatibility with button.py
            if force_channels:
                self.invitelink = self.invitelinks.get(force_channels[0])
                if len(force_channels) > 1:
                    self.invitelink2 = self.invitelinks.get(force_channels[1])

        # Setup database channel (dynamic from DB)
        db_channel_id = db_settings.get_db_channel()
        try:
            db_channel = await self.get_chat(db_channel_id)
            self.db_channel = db_channel
            test = await self.send_message(chat_id=db_channel.id, text="Test Message", disable_notification=True)
            await test.delete()
            self.LOGGER(__name__).info(
                f"CHANNEL_ID Database detected!\n┌ Title: {db_channel.title}\n└ Chat ID: {db_channel.id}\n——"
            )
        except Exception as e:
            self.LOGGER(__name__).warning(e)
            self.LOGGER(__name__).warning(
                f"Pastikan @{self.username} adalah admin di Channel DataBase anda, CHANNEL_ID Saat Ini: {db_channel_id}"
            )
            self.LOGGER(__name__).info(
                "Bot Berhenti. Gabung Group https://t.me/SharingUserbot untuk Bantuan"
            )
            sys.exit()

        self.set_parse_mode(enums.ParseMode.HTML)
        self.LOGGER(__name__).info(
            f"[🔥 BERHASIL DIAKTIFKAN! 🔥]\n\nBOT Dibuat oleh @{OWNER}\nJika @{OWNER} Membutuhkan Bantuan, Silahkan Tanyakan di Grup https://t.me/SharingUserbot"
        )

    async def stop(self, *args):
        await super().stop()
        self.LOGGER(__name__).info("Bot stopped.")
