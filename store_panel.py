"""File-store screens of the Settings menu:
   📁 FILES  ·  📜 LOG CHANNEL  ·  ♾ PERMANENT LINK  ·  🎞 START STICKER  (+ the paged links list)
Each *_screen() returns (text, rows); the BACK row is added by pages.render_screen()."""
from aiogram import F, Router
from aiogram.types import CallbackQuery, InlineKeyboardMarkup

import config
from db import db
from plugins.linkcrypt import link_url
from plugins.permalink import DEFAULT_TEMPLATE, enabled as permalink_on, permanent_url
from ui import PER_PAGE, admin_filter, b, pager, tick, timer_btn

store_router = Router()
store_router.callback_query.filter(admin_filter)


def files_screen():
    protect = db.get("protect_content") == "1"
    text = ("📁 <b>FILES</b>\n\n"
            f"🗄 DB channel: <code>{db.get('db_channel') or 'not set'}</code>\n"
            f"🛡 Protect content: {'ON ✅' if protect else 'OFF ❌'}\n\n"
            "Commands: /genlink · /batch · /custom_batch")
    rows = [
        [b(tick("DB Channel", db.get("db_channel")), "c:db_channel:fl"), b("🔗 Links", "lk:0")],
        [timer_btn("autodel_minutes", "fl", on=db.geti("autodel_minutes", 0) > 0)],
        [b(tick("Protect Content", protect), "t:protect_content:fl")],
    ]
    return text, rows


def log_screen():
    ch = db.get("log_channel")
    text = ("📜 <b>LOG CHANNEL</b>\n\n"
            f"Channel: <code>{ch or 'not set'}</code>\n\n"
            "The bot posts here:\n• <code>#new_user</code> — profile of every new user\n"
            "• <code>#restart</code> — every deploy / restart\n• <code>#admin_added</code> / <code>#admin_removed</code>\n\n"
            "Optional. The bot must be admin in the channel.")
    rows = [[b(tick("Log Channel", ch), "c:log_channel:lg"), b("🗑 Remove", "rm:log_channel:lg")]]
    return text, rows


def perm_screen():
    on = permalink_on()
    warn = "" if config.LINK_SECRET else ("\n⚠️ <b>LINK_SECRET</b> is not set on Render — set it first "
                                          "(any long text, never change it), otherwise this can't be switched ON.")
    text = ("♾ <b>PERMANENT LINK</b>\n\n"
            f"Status: {'ON ✅' if on else 'OFF ❌'}\n"
            f"Redirector: <code>{db.get('permalink_url') or DEFAULT_TEMPLATE}</code>\n\n"
            "Every new link is shown twice: the bot link and a permanent link through your redirector page. "
            "If the bot is banned, change BOT_TOKEN on Render and all permanent links open the new bot."
            f"{warn}")
    rows = [[b(tick("Permanent Link", on), "t:permalink_on:pm"), b("🌐 Redirector", "s:permalink_url:pm")]]
    return text, rows


def sticker_screen():
    st = db.get("start_sticker")
    text = ("🎞 <b>START STICKER</b>\n\n"
            f"Sticker: {'✅ set' if st else '❌ not set'}\n"
            f"Time: <b>{db.geti('sticker_secs', 2)}s</b>\n\n"
            "Plays for a few seconds on /start (also via file links), then it is deleted "
            "and the welcome message appears.")
    rows = [
        [b(tick("Start Sticker", st), "k:start_sticker:st"), b("🗑 Remove", "rm:start_sticker:st")],
        [timer_btn("sticker_secs", "st")],
    ]
    return text, rows


# ---------- links list (5 per page, Back / Next) ----------
async def links_view(page: int = 0):
    total = await db.links.count_documents({})
    if not total:
        return ("🔗 <b>Links</b>\n\nNo links yet. Use /genlink, /batch or /custom_batch.",
                InlineKeyboardMarkup(inline_keyboard=[[b("⬅️ Back", "fl:home")]]))
    page, nav = pager("lk", page, total)
    docs = await db.links.find().sort("created", -1).skip(page * PER_PAGE).limit(PER_PAGE).to_list(PER_PAGE)
    lines, rows = [], []
    for i, d in enumerate(docs, page * PER_PAGE + 1):
        n = len(d["ids"]) if "ids" in d else d["last"] - d["first"] + 1
        extra = f"\n   ♾ {permanent_url(d['_id'])}" if permalink_on() else ""
        lines.append(f"{i}. {d['kind']} · {n} file(s) · 👁 {d.get('views', 0)}\n   {link_url(d['_id'])}{extra}")
        rows.append([b(f"🗑 Delete #{i}", f"d:{d['_id']}:{page}")])
    if nav:
        rows.append(nav)
    rows.append([b("⬅️ Back", "fl:home")])
    return (f"🔗 <b>Links</b> · {total} total (tap 🗑 to delete)\n\n" + "\n".join(lines),
            InlineKeyboardMarkup(inline_keyboard=rows))


async def _show_links(c: CallbackQuery, page: int):
    text, kb = await links_view(page)
    try:
        await c.message.edit_text(text, reply_markup=kb, disable_web_page_preview=True)
    except Exception:
        pass


@store_router.callback_query(F.data.startswith("lk:"))
async def open_links(c: CallbackQuery):
    await _show_links(c, int(c.data.split(":")[1]))
    await c.answer()


@store_router.callback_query(F.data.startswith("d:"))
async def delete_link(c: CallbackQuery):
    parts = c.data.split(":")
    await db.links.delete_one({"_id": parts[1]})
    await _show_links(c, int(parts[2]) if len(parts) > 2 else 0)
    await c.answer("Deleted ✅")
