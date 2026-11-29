"""♾ Permanent links.

A permanent link points to YOUR redirector page (Vercel), not to the bot:
    https://your-redirector.vercel.app/?p=<encrypted payload>
The page asks this bot's web server (/bot.json) for the CURRENT bot username and sends the user to
    https://t.me/<current bot>?start=<same payload>

If your bot gets banned / copyright-struck: create a new bot, change BOT_TOKEN in Render
(keep MONGO_URI, DB_NAME and LINK_SECRET the same) -> every permanent link works with the new bot.
Settings:  permalink_on (ON/OFF)   permalink_url (redirector template, default below)
"""
from db import db
from plugins.linkcrypt import encode_payload

DEFAULT_TEMPLATE = "https://claude-anuu.vercel.app/?p={payload}"


def enabled() -> bool:
    return db.get("permalink_on") == "1"


def template() -> str:
    return db.get("permalink_url") or DEFAULT_TEMPLATE


def permanent_url(code: str) -> str:
    return template().replace("{payload}", encode_payload(code))


def normalize_template(v: str):
    """Accepts 'https://site.app', 'https://site.app/?x=1' or a full template with {payload}.
    Returns a template containing {payload}, or None if it is not a valid http(s) link."""
    v = (v or "").strip()
    if not v.startswith(("http://", "https://")) or " " in v or len(v) > 300:
        return None
    if "{payload}" in v:
        return v
    return v + "&p={payload}" if "?" in v else v.rstrip("/") + "/?p={payload}"
