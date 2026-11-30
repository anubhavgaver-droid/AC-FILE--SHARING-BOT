"""⚙️ BOT SETTINGS - a menu of big full-width buttons (one per row), each opening its own screen.

   🖼 WELCOME · 🔐 VERIFICATION · 📁 FILES · 📢 FORCE-SUB · 📜 LOG CHANNEL ·
   ♾ PERMANENT LINK · 🎞 START STICKER · 🛠 GENERAL

Screen codes (used in callback data  t:<key>:<screen>, s:<key>:<screen> ...  and  <screen>:home):
   w = welcome   vf = verification   fl = files   lg = log channel
   pm = permanent link   st = start sticker   gn = general      a = this hub
"""
from aiogram.types import InlineKeyboardMarkup

import config
from db import db
from store_panel import files_screen, log_screen, perm_screen, sticker_screen
from plugins.permalink import enabled as permalink_on
from ui import b
from verify_panel import MODE_NAMES, current_mode, verify_screen
from welcome import welcome_screen


def general_screen():
    n = len(db.admin_ids)
    text = (f"🛠 <b>GENERAL</b>\n\n👥 Owners & admins: <b>{n}</b>\n🤖 Version: <code>v{config.VERSION}</code>")
    rows = [
        [b(f"👥 Admins ({n})", "ad:menu"), b("📊 Stats", "a:stats")],
        [b("📢 Broadcast", "a:bc"), b("🚫 Ban / Unban", "a:ban")],
        [b("🔄 Restart Bot", "a:restart")],
    ]
    return text, rows


SCREENS = {
    "w": welcome_screen, "vf": verify_screen, "fl": files_screen, "lg": log_screen,
    "pm": perm_screen, "st": sticker_screen, "gn": general_screen,
}


def hub_view():
    on = db.get("verify_enabled") == "1"
    text = (f"⚙️ <b>BOT SETTINGS</b> · v{config.VERSION}\n\n"
            f"🔐 Verification: {'✅ ON · ' + MODE_NAMES[current_mode()] if on else '❌ OFF'}\n"
            f"♾ Permanent link: {'✅ ON' if permalink_on() else '❌ OFF'}\n"
            f"📢 Force-sub: {db.fsub_n}/{config.FSUB_MAX} channels")
    rows = [
        [b("🖼 WELCOME", "w:home")],
        [b("🔐 VERIFICATION", "vf:home")],
        [b("📁 FILES", "fl:home")],
        [b("📢 FORCE-SUB", "fs:menu")],
        [b("📜 LOG CHANNEL", "lg:home")],
        [b("♾ PERMANENT LINK", "pm:home")],
        [b("🎞 START STICKER", "st:home")],
        [b("🛠 GENERAL", "gn:home")],
        [b("⬅️ BACK", "u:home")],
    ]
    return text, InlineKeyboardMarkup(inline_keyboard=rows)


def render_screen(code: str):
    """(text, keyboard) of one screen, with a BACK button to the hub."""
    text, rows = SCREENS[code]()
    return text, InlineKeyboardMarkup(inline_keyboard=rows + [[b("⬅️ BACK", "a:home")]])


def view_for(code: str):
    """Hub for 'a', otherwise the screen with that code."""
    return hub_view() if code not in SCREENS else render_screen(code)
