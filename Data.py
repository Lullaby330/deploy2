# Credits: @mrismanaziz
# FROM File-Sharing-Man 
# t.me/SharingUserbot & t.me/Lunatic0de

from pyrogram.types import InlineKeyboardButton

class Data:
    HELP = """
 ❏ Perintah untuk Pengguna BOT
 ├ /start - Mulai Bot
 ├ /about - Tentang Bot ini
 ├ /help - Bantuan Perintah Bot ini
 ├ /ping - Untuk mengecek bot hidup
 └ /uptime - Untuk melihat status bot 

 ❏ Perintah Untuk Admin BOT
 ├ /settings - Lihat konfigurasi bot
 ├ /admins - List admin
 ├ /addadmin <id> - Tambah admin
 ├ /deladmin <id> - Hapus admin
 ├ /listforcesub - List force sub channels
 ├ /addforcesub <id> - Tambah force sub
 ├ /delforcesub <id> - Hapus force sub
 ├ /setforcesub <id1,id2> - Set semua force sub
 ├ /setdbchannel <id> - Ganti channel database
 ├ /users - Untuk melihat statistik pengguna bot
 ├ /batch - Untuk membuat link lebih dari satu file
 ├ /speedtest - Untuk Mengetes kecepatan server bot
 └ /broadcast - Untuk mengirim pesan broadcast ke pengguna bot

👨‍💻 Develoved by @Lunatic0de
"""

    close = [
        [InlineKeyboardButton("ᴛᴜᴛᴜᴘ", callback_data="close")]
    ]

    mbuttons = [
        [
            InlineKeyboardButton("ʜᴇʟᴘ & ᴄᴏᴍᴍᴀɴᴅs", callback_data="help"),
            InlineKeyboardButton("ᴛᴜᴛᴜᴘ", callback_data="close")
        ],
    ]

    buttons = [
        [
            InlineKeyboardButton("ᴛᴇɴᴛᴀɴɢ sᴀʏᴀ", callback_data="about"),
            InlineKeyboardButton("ᴛᴜᴛᴜᴘ", callback_data="close")
        ],
    ]

    ABOUT = """
Tentang Bot ini:

@{} adalah Bot Telegram untuk menyimpan Postingan atau File yang dapat Diakses melalui Link Khusus.

 • Creator: @{}
 • Framework: Pyrogram
 • Source Code: File-Sharing-Man v4

👨‍💻 Develoved by @Lunatic0de
"""
