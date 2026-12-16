from pyrogram.types import InlineKeyboardButton
import settings as db_settings


def start_button(client):
    """Generate start buttons based on force sub channels."""
    force_channels = db_settings.get_force_sub_channels()

    if not force_channels:
        buttons = [
            [
                InlineKeyboardButton(text="Close", callback_data="close"),
            ],
        ]
        return buttons

    # Build buttons for each force sub channel
    row = []
    for cid in force_channels:
        link = getattr(client, 'invitelinks', {}).get(cid)
        if link:
            row.append(InlineKeyboardButton(text=f"Channel {cid}", url=link))

    if row:
        buttons = [row]
    else:
        buttons = []

    buttons.append([InlineKeyboardButton(text="Close", callback_data="close")])
    return buttons


def fsub_button(client, message):
    """Generate force subscribe buttons."""
    force_channels = db_settings.get_force_sub_channels()

    buttons = []
    row = []
    for cid in force_channels:
        link = getattr(client, 'invitelinks', {}).get(cid)
        if link:
            row.append(InlineKeyboardButton(text=f"Join", url=link))

    if row:
        buttons.append(row)

    try:
        buttons.append(
            [
                InlineKeyboardButton(
                    text="Coba Lagi",
                    url=f"https://t.me/{client.username}?start={message.command[1]}",
                )
            ]
        )
    except IndexError:
        pass

    return buttons
