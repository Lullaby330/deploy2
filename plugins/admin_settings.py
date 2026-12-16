"""
Admin Settings Management Commands
- /settings - View bot configuration
- /admins - List all administrators
- /addadmin <user_id> - Add new administrator
- /deladmin <user_id> - Remove administrator (cannot remove owner)
- /setforcesub <ids> - Set force sub channels (comma-separated)
- /addforcesub <channel_id> - Add one force sub channel
- /delforcesub <channel_id> - Remove one force sub channel
- /listforcesub - List all force sub channels
- /setdbchannel <channel_id> - Change database channel

ALL admins have the same power as the owner (except owner cannot be deleted).
"""
from pyrogram import Client, filters
from pyrogram.types import Message

from bot import Bot
from config import OWNER
import settings as db_settings


def is_owner_or_admin(message: Message) -> bool:
    """Check if user is owner or admin."""
    user_id = message.from_user.id
    admins = db_settings.get_admins()
    return user_id == int(OWNER) or user_id in admins


# Single filter: both owner AND admins can use these commands
owner_admin_filter = filters.create(lambda _, __, m: m.from_user and is_owner_or_admin(m))


@Bot.on_message(filters.private & filters.command("settings") & owner_admin_filter)
async def show_settings(client: Bot, message: Message):
    admins = db_settings.get_admins()
    fsub_channels = db_settings.get_force_sub_channels()
    db_channel = db_settings.get_db_channel()

    text = "⚙️ **Bot Configuration:**\n\n"
    text += f"👤 Owner: `{OWNER}`\n"
    text += f"👥 Admins ({len(admins)}): {', '.join(str(a) for a in admins)}\n"
    text += f"📢 Force Sub Channels ({len(fsub_channels)}): {', '.join(str(c) for c in fsub_channels) if fsub_channels else 'None'}\n"
    text += f"💾 DB Channel: `{db_channel}`\n\n"
    text += "**Available Commands:**\n"
    text += "/admins - List admins\n"
    text += "/addadmin <id> - Add admin\n"
    text += "/deladmin <id> - Remove admin\n"
    text += "/listforcesub - List force sub channels\n"
    text += "/addforcesub <id> - Add force sub\n"
    text += "/delforcesub <id> - Remove force sub\n"
    text += "/setforcesub <id1,id2,...> - Set all force subs\n"
    text += "/setdbchannel <id> - Change DB channel"

    await message.reply_text(text)


@Bot.on_message(filters.private & filters.command("admins") & owner_admin_filter)
async def list_admins(client: Bot, message: Message):
    admins = db_settings.get_admins()
    text = "👥 **Administrator List:**\n\n"
    for a in sorted(admins):
        prefix = "👑 (Owner)" if a == int(OWNER) else ""
        text += f"• `{a}` {prefix}\n"
    await message.reply_text(text)


@Bot.on_message(filters.private & filters.command("addadmin") & owner_admin_filter)
async def add_admin_cmd(client: Bot, message: Message):
    if len(message.command) < 2:
        # Try to get from replied message
        if message.reply_to_message and message.reply_to_message.from_user:
            user_id = message.reply_to_message.from_user.id
        else:
            return await message.reply_text("Usage: /addadmin <user_id>\nOr reply to user's message with /addadmin")
    else:
        try:
            user_id = int(message.command[1])
        except ValueError:
            return await message.reply_text("❌ Invalid user ID. Must be a number.")

    added = db_settings.add_admin(user_id)
    if added:
        await message.reply_text(f"✅ Added `{user_id}` as administrator.")
    else:
        await message.reply_text(f"ℹ️ `{user_id}` is already an administrator.")


@Bot.on_message(filters.private & filters.command("deladmin") & owner_admin_filter)
async def del_admin_cmd(client: Bot, message: Message):
    if len(message.command) < 2:
        if message.reply_to_message and message.reply_to_message.from_user:
            user_id = message.reply_to_message.from_user.id
        else:
            return await message.reply_text("Usage: /deladmin <user_id>\nOr reply to user's message with /deladmin")
    else:
        try:
            user_id = int(message.command[1])
        except ValueError:
            return await message.reply_text("❌ Invalid user ID. Must be a number.")

    if user_id == int(OWNER):
        return await message.reply_text("❌ Cannot remove the owner!")

    removed = db_settings.remove_admin(user_id)
    if removed:
        await message.reply_text(f"✅ Removed `{user_id}` from administrators.")
    else:
        await message.reply_text(f"ℹ️ `{user_id}` is not an administrator.")


@Bot.on_message(filters.private & filters.command("listforcesub") & owner_admin_filter)
async def list_forcesub(client: Bot, message: Message):
    channels = db_settings.get_force_sub_channels()
    if not channels:
        return await message.reply_text("📢 No force sub channels configured.\n\nUse /addforcesub <channel_id> to add one.")

    text = "📢 **Force Sub Channels:**\n\n"
    for i, ch in enumerate(channels, 1):
        text += f"{i}. `{ch}`\n"
    text += f"\nTotal: {len(channels)} channels"
    await message.reply_text(text)


@Bot.on_message(filters.private & filters.command("addforcesub") & owner_admin_filter)
async def add_forcesub(client: Bot, message: Message):
    if len(message.command) < 2:
        return await message.reply_text("Usage: /addforcesub <channel_id>\nExample: /addforcesub -1001234567890")

    try:
        channel_id = int(message.command[1])
    except ValueError:
        return await message.reply_text("❌ Invalid channel ID. Must be a number (e.g., -1001234567890).")

    # Verify bot can access the channel
    try:
        chat = await client.get_chat(channel_id)
        link = chat.invite_link
        if not link:
            await client.export_chat_invite_link(channel_id)
            link = (await client.get_chat(channel_id)).invite_link
        client.invitelinks = getattr(client, 'invitelinks', {})
        client.invitelinks[channel_id] = link
    except Exception as e:
        return await message.reply_text(
            f"❌ Cannot access channel `{channel_id}`:\n{e}\n\n"
            "Make sure the bot is admin in that channel with 'Invite Users via Link' permission."
        )

    added = db_settings.add_force_sub_channel(channel_id)
    if added:
        await message.reply_text(f"✅ Added channel `{channel_id}` ({chat.title}) to force sub list.\n\nTotal force sub channels: {len(db_settings.get_force_sub_channels())}")
    else:
        await message.reply_text(f"ℹ️ Channel `{channel_id}` is already in the force sub list.")


@Bot.on_message(filters.private & filters.command("delforcesub") & owner_admin_filter)
async def del_forcesub(client: Bot, message: Message):
    if len(message.command) < 2:
        return await message.reply_text("Usage: /delforcesub <channel_id>\nExample: /delforcesub -1001234567890")

    try:
        channel_id = int(message.command[1])
    except ValueError:
        return await message.reply_text("❌ Invalid channel ID. Must be a number.")

    removed = db_settings.remove_force_sub_channel(channel_id)
    if removed:
        remaining = db_settings.get_force_sub_channels()
        await message.reply_text(f"✅ Removed channel `{channel_id}` from force sub list.\nRemaining: {len(remaining)} channels")
    else:
        await message.reply_text(f"ℹ️ Channel `{channel_id}` is not in the force sub list.")


@Bot.on_message(filters.private & filters.command("setforcesub") & owner_admin_filter)
async def set_forcesub(client: Bot, message: Message):
    if len(message.command) < 2:
        return await message.reply_text("Usage: /setforcesub <id1,id2,id3,...>\nExample: /setforcesub -1001234567890,-1009876543210\n\nUse 0 to disable: /setforcesub 0")

    raw = message.command[1]
    if raw == "0":
        db_settings.set_force_sub_channels([])
        client.invitelinks = {}
        return await message.reply_text("✅ Force sub disabled. All channels removed.")

    try:
        channel_ids = [int(x.strip()) for x in raw.split(",") if x.strip().lstrip("-").isdigit()]
    except ValueError:
        return await message.reply_text("❌ Invalid format. Use comma-separated numbers: /setforcesub -100111,-100222")

    if not channel_ids:
        return await message.reply_text("❌ No valid channel IDs found.")

    # Verify each channel
    valid_channels = []
    errors = []
    client.invitelinks = {}
    for cid in channel_ids:
        try:
            chat = await client.get_chat(cid)
            link = chat.invite_link
            if not link:
                await client.export_chat_invite_link(cid)
                link = (await client.get_chat(cid)).invite_link
            client.invitelinks[cid] = link
            valid_channels.append(cid)
        except Exception as e:
            errors.append(f"  • `{cid}`: {e}")

    db_settings.set_force_sub_channels(valid_channels)

    text = f"✅ Force sub channels updated!\nActive: {len(valid_channels)} channels\n"
    if errors:
        text += f"\n⚠️ Skipped ({len(errors)}):\n" + "\n".join(errors)
    await message.reply_text(text)


@Bot.on_message(filters.private & filters.command("setdbchannel") & owner_admin_filter)
async def set_dbchannel(client: Bot, message: Message):
    if len(message.command) < 2:
        return await message.reply_text("Usage: /setdbchannel <channel_id>\nExample: /setdbchannel -1001234567890")

    try:
        channel_id = int(message.command[1])
    except ValueError:
        return await message.reply_text("❌ Invalid channel ID. Must be a number.")

    # Verify bot can post in the channel
    try:
        chat = await client.get_chat(channel_id)
        test = await client.send_message(chat.id, "Test Message", disable_notification=True)
        await test.delete()
    except Exception as e:
        return await message.reply_text(f"❌ Cannot use channel `{channel_id}`:\n{e}\n\nMake sure bot is admin there with post permissions.")

    db_settings.set_db_channel(channel_id)
    client.db_channel = chat

    await message.reply_text(
        f"✅ Database channel changed to `{channel_id}` ({chat.title}).\n\n"
        "⚠️ Links generated before this change will stop working!"
    )
