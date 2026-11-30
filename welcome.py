"""Welcome / home page: text + optional photo (with blur = Telegram spoiler) + the settings screen for it.

Photo + blur:  the photo is sent with has_spoiler=True, so Telegram hides it behind a blur until the user taps it.
The text becomes the caption (max 1024 chars). If it is longer, the photo is sent first and the text after it.
"""
import html
import logging

from aiogram import Bot
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup

from db import db
from ui import b, tick

log = logging.getLogger("welcome")
CAPTION_MAX = 1024


def welcome_text(user_id: int, first_name) -> str:
    name = html.escape(first_name or "User")
    return (db.get("welcome")
            .replace("{name}", name)
            .replace("{mention}", f'<a href="tg://user?id={user_id}">{name}</a>')
            .replace("{id}", str(user_id)))


def home_kb(uid: int = 0) -> InlineKeyboardMarkup:
    rows = [[InlineKeyboardButton(text="ℹ️ About", callback_data="u:about"),
             InlineKeyboardButton(text="✨ Features", callback_data="u:features")]]
    if db.is_admin(uid):  # only owners / admins see this
        rows.append([InlineKeyboardButton(text="⚙️ Settings", callback_data="a:home")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


async def send_welcome(bot: Bot, chat_id: int, user_id: int, first_name):
    text = welcome_text(user_id, first_name)
    kb = home_kb(user_id)
    photo = db.get("welcome_photo")
    if photo:
        blur = db.get("welcome_blur") == "1"
        try:
            if len(text) <= CAPTION_MAX:
                await bot.send_photo(chat_id, photo, caption=text, reply_markup=kb, has_spoiler=blur)
                return
            await bot.send_photo(chat_id, photo, has_spoiler=blur)  # text too long for a caption
        except Exception as e:
            log.warning("welcome photo failed (%s) - sending text only", e)
    await bot.send_message(chat_id, text, reply_markup=kb)


async def edit_screen(c: CallbackQuery, text: str, kb):
    """Edit the home message - works for both photo messages (caption) and plain text messages."""
    try:
        if c.message.photo:
            await c.message.edit_caption(caption=text, reply_markup=kb)
        else:
            await c.message.edit_text(text, reply_markup=kb)
    except Exception:
        pass  # "message is not modified"


# ======================= settings screen (🖼 WELCOME) =======================
def welcome_screen():
    """Returns (text, rows) - the BACK row is added by pages.render_screen()."""
    photo = db.get("welcome_photo")
    blur = db.get("welcome_blur") == "1"
    preview = html.escape(db.get("welcome").replace("\n", " ")[:110])
    text = ("🖼 <b>WELCOME</b>\n\nThe first message users see after /start.\n\n"
            f"📝 Text: <code>{preview}</code>\n"
            f"🖼 Photo: {'✅ set' if photo else '❌ not set'}\n"
            f"🌫 Blur: {'ON ✅' if blur else 'OFF ❌'} <i>(photo stays hidden until the user taps it)</i>\n\n"
            "Placeholders: <code>{name}</code> <code>{mention}</code> <code>{id}</code>")
    rows = [
        [b("📝 Welcome Text", "s:welcome:w")],
        [b(tick("Welcome Photo", photo), "ph:welcome_photo:w"), b("🗑 Remove Photo", "rm:welcome_photo:w")],
        [b(tick("Blur Mode", blur), "t:welcome_blur:w")],
        [b("👁 Preview", "w:preview")],
    ]
    return text, rows
