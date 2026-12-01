"""⚙️ BOT SETTINGS - big full-width buttons like the reference bot, each opening its own screen.

   🎯 MONETAG ADS ─ 🔑 account · 🎛 ads mode · 🍿 tutorial · 🎓 ads watched today · ON/OFF
   ⏰ TOKEN VERIFICATION ─ FIRST / SECOND verification (shortener, tutorial, time, verified today, ON/OFF)
   📢 FORCE SUBSCRIBE · 🖼 WELCOME · 🎞 START STICKER · ♻️ AUTO DELETE · 📜 LOG CHANNEL
   ♾ PERMANENT LINK · 🔒 PROTECT CONTENT · 📁 FILES · 🛠 GENERAL

Screen codes (callback data  t:<key>:<screen>, s:<key>:<screen> ...  and  <screen>:home):
   mt monetag · ma monetag account · mm ads mode · tk token verification · v1 first · v2 second
   w welcome · fl files · lg log channel · pm permanent link · st start sticker · gn general · a = this hub
"""
from aiogram.types import InlineKeyboardMarkup

import config
from db import STATE, db
from meta import fmt_value
from plugins.permalink import enabled as permalink_on
from plugins.verify import active_steps
from store_panel import files_screen, log_screen, perm_screen, sticker_screen
from ui import b, pdot, quote
from verify_panel import (ads_mode_screen, first_screen, monetag_account_screen, monetag_screen,
                          second_screen, token_screen)
from welcome import welcome_screen


def general_screen():
    from ui import screen_text
    n = len(db.admin_ids)
    text = screen_text("🛠", "GENERAL", "ADMINS, STATISTICS, BROADCAST, BAN AND RESTART.",
                       f"OWNERS & ADMINS - <b>{n}</b>", f"VERSION - <code>v{config.VERSION}</code>")
    rows = [
        [b(f"👥 ADMINS ({n})", "ad:menu"), b("📊 STATS", "a:stats")],
        [b("📢 BROADCAST", "a:bc"), b("🚫 BAN / UNBAN", "a:ban")],
        [b("🔄 RESTART BOT", "a:restart")],
    ]
    return text, rows


SCREENS = {
    "mt": monetag_screen, "ma": monetag_account_screen, "mm": ads_mode_screen,
    "tk": token_screen, "v1": first_screen, "v2": second_screen,
    "w": welcome_screen, "fl": files_screen, "lg": log_screen,
    "pm": perm_screen, "st": sticker_screen, "gn": general_screen,
}
BACKS = {"ma": "mt", "mm": "mt", "v1": "tk", "v2": "tk"}  # everything else goes back to the hub ("a")


def hub_view():
    ad = db.geti("autodel_minutes", 0)
    token_on = bool(active_steps())
    text = (f"⚙️ <b>BOT SETTINGS</b>\n\n"
            + quote("CUSTOMIZE YOUR SETTINGS AS PER YOUR NEED.") + "\n\n"
            + quote("NOTE: THESE SETTINGS APPLY TO ALL LINKS CREATED BY THIS BOT, BY THE OWNER AND BY ALL ADMINS.")
            + f"\n\n<i>v{config.VERSION} · @{STATE['bot'] or 'bot'}</i>")
    rows = [
        [b(f"🎯 MONETAG ADS  {pdot(db.get('monetag_on') == '1')}", "mt:home")],
        [b(f"⏰ TOKEN VERIFICATION  {pdot(token_on)}", "tk:home")],
        [b(f"📢 FORCE SUBSCRIBE  ({db.fsub_n}/{config.FSUB_MAX})", "fs:menu")],
        [b("🖼 WELCOME", "w:home"), b(f"🎞 START STICKER  {pdot(db.get('start_sticker'))}", "st:home")],
        [b(f"♻️ AUTO DELETE  ({fmt_value('min', ad)})", "tm:autodel_minutes:a"),
         b(f"📜 LOG CHANNEL  {pdot(db.get('log_channel'))}", "lg:home")],
        [b(f"♾ PERMANENT LINK  {pdot(permalink_on())}", "pm:home")],
        [b(f"🔒 PROTECT CONTENT - {'✅' if db.get('protect_content') == '1' else '❌'}", "t:protect_content:a")],
        [b("📁 FILES", "fl:home"), b("🛠 GENERAL", "gn:home")],
        [b("⬅️ BACK", "u:home")],
    ]
    return text, InlineKeyboardMarkup(inline_keyboard=rows)


def render_screen(code: str):
    """(text, keyboard) of one screen, with a BACK button (to its parent screen or the hub)."""
    text, rows = SCREENS[code]()
    back = BACKS.get(code, "a")
    return text, InlineKeyboardMarkup(inline_keyboard=rows + [[b("⬅️ BACK", f"{back}:home")]])


def view_for(code: str):
    """Hub for 'a', otherwise the screen with that code."""
    return hub_view() if code not in SCREENS else render_screen(code)
