"""🔐 VERIFICATION screen.

  [✅ Verification: ON / ❌ OFF]        one switch for both types
  [🎯 Monetag Ad] [🔗 Shortener]        choose the type (only one is used at a time)
  + all settings of the chosen type (zone / tag / unlock time  OR  shortener / steps / gap / access ...)
"""
from aiogram import F, Router
from aiogram.types import CallbackQuery

from db import STATE, db
from meta import LABELS
from plugins.shortener import describe, shorten
from ui import admin_filter, b, tick, timer_btn

verify_router = Router()
verify_router.callback_query.filter(admin_filter)

MODE_NAMES = {"monetag": "Monetag Ad", "shortener": "Shortener"}


def current_mode() -> str:
    m = db.get("verify_mode")
    return m if m in MODE_NAMES else "monetag"


def verify_screen():
    """Returns (text, rows) - the BACK row is added by pages.render_screen()."""
    mode, on = current_mode(), db.get("verify_enabled") == "1"
    head = ("🔐 <b>VERIFICATION</b>\n\n"
            f"Status: {'✅ <b>ON</b>' if on else '❌ <b>OFF</b> — users get files directly'}\n"
            f"Type: <b>{MODE_NAMES[mode]}</b> <i>(only one type is used at a time)</i>\n\n")
    detail, rows = _monetag() if mode == "monetag" else _shortener()
    top = [
        [b("✅ Verification: ON" if on else "❌ Verification: OFF", "t:verify_enabled:vf")],
        [b(("✅ " if mode == "monetag" else "") + "🎯 Monetag Ad", "vp:type:monetag"),
         b(("✅ " if mode == "shortener" else "") + "🔗 Shortener", "vp:type:shortener")],
    ]
    return head + detail, top + rows


def _monetag():
    zone = db.get("zone_id")
    warn = "" if zone else "\n⚠️ Set the Zone ID first — verification can't be switched ON without it."
    text = (f"🆔 Zone: <code>{zone or 'not set'}</code>\n"
            f"🔗 SDK: <code>{db.get('sdk_url')}</code>\n"
            f"Users watch one short ad in the mini app, then get free access.{warn}")
    rows = [
        [b(tick("Zone ID", zone), "s:zone_id:vf"), b("🔗 SDK URL", "s:sdk_url:vf")],
        [b(tick("Verify Tag", db.get("verify_tag")), "s:verify_tag:vf"), timer_btn("verify_minutes", "vf")],
        [b(tick("Tutorial Video", db.get("tut_monetag")), "s:tut_monetag:vf")],
    ]
    return text, rows


def _shortener():
    steps = max(1, min(db.geti("sv_steps", 2), 2))
    gap, hours = db.geti("sv_gap_min", 60), db.geti("sv_access_hours", 24)
    cycle = (f"Verify 1/2 → free access {gap} min → Verify 2/2 → free access {hours} h"
             if steps == 2 else f"Verify 1/1 → free access {hours} h")
    warn = "" if db.get("sh1") else "\n⚠️ Set Shortener 1 first — verification can't be switched ON without it."
    text = (f"🔗 Shortener 1: <code>{describe(db.get('sh1')) or 'not set'}</code>\n"
            f"🔗 Shortener 2: <code>{describe(db.get('sh2')) or 'uses Shortener 1'}</code>\n"
            f"📋 {cycle}\n🌙 Unfinished progress resets at midnight (India time).{warn}")
    rows = [
        [b(tick("Shortener 1", db.get("sh1")), "s:sh1:vf"), b(tick("Shortener 2", db.get("sh2")), "s:sh2:vf")],
        [timer_btn("sv_steps", "vf"), timer_btn("sv_gap_min", "vf")],
        [timer_btn("sv_access_hours", "vf"), timer_btn("sv_min_secs", "vf")],
        [b(tick("Tutorial Video", db.get("tut_shortener")), "s:tut_shortener:vf"), b("🧪 Test", "vp:test")],
    ]
    return text, rows


@verify_router.callback_query(F.data.startswith("vp:type:"))
async def pick_type(c: CallbackQuery):
    mode = c.data.split(":")[2]
    if mode not in MODE_NAMES:
        await c.answer()
        return
    await db.set("verify_mode", mode)
    from pages import render_screen  # lazy import (pages imports this module)
    text, kb = render_screen("vf")
    try:
        await c.message.edit_text(text, reply_markup=kb)
    except Exception:
        pass
    await c.answer(f"Type: {MODE_NAMES[mode]}")


@verify_router.callback_query(F.data == "vp:test")
async def test_shortener(c: CallbackQuery):
    raw = db.get("sh1")
    if not raw:
        await c.answer("Set Shortener 1 first.", show_alert=True)
        return
    await c.answer("Testing…")
    url = await shorten(raw, f"https://t.me/{STATE['bot']}?start=test")
    if url:
        await c.message.answer(f"✅ <b>Shortener works!</b>\n\n{url}", disable_web_page_preview=True)
    else:
        await c.message.answer("❌ <b>Shortener test failed.</b>\nCheck the domain and API key "
                               "(or the API URL format) and try again.")
