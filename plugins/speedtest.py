import os
import speedtest
import requests
from pyrogram import filters
from pyrogram.types import Message
from bot import Bot
import settings as db_settings


def is_admin_filter():
    async def func(_, __, message):
        if not message.from_user:
            return False
        admins = db_settings.get_admins()
        return message.from_user.id in admins
    return filters.create(func)


admin_f = is_admin_filter()


@Bot.on_message(filters.command("speedtest") & admin_f)
async def run_speedtest(client: Bot, message: Message):
    m = await message.reply_text("⚡️ Running Server Speedtest")

    try:
        test = speedtest.Speedtest()
        test.get_best_server()

        m = await m.edit("⚡️ Running Download Speedtest..")
        download_speed = test.download() / 1024 / 1024

        m = await m.edit("⚡️ Running Upload Speedtest...")
        upload_speed = test.upload() / 1024 / 1024

        test.results.share()
        result = test.results.dict()
    except Exception as e:
        await m.edit(str(e))
        return

    m = await m.edit("🔄 Sharing Speedtest Results")

    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        response = requests.get(result["share"], headers=headers)
        response.raise_for_status()
        content = response.content

        path = "speedtest_result.png"
        with open(path, "wb") as file:
            file.write(content)
    except requests.exceptions.RequestException as req_err:
        await m.edit(f"Error downloading: {req_err}")
        return

    output = f"""💡 SpeedTest Results
Client:
ISP: {result['client']['isp']}
Country: {result['client']['country']}
Server:
Name: {result['server']['name']}
Country: {result['server']['country']}, {result['server']['cc']}
Sponsor: {result['server']['sponsor']}
⚡️ Ping: {result['ping']}
🚀 Download Speed: {download_speed:.2f} Mbps
🚀 Upload Speed: {upload_speed:.2f} Mbps"""

    msg = await client.send_photo(
        chat_id=message.chat.id, photo=path, caption=output
    )
    os.remove(path)
    await m.delete()
