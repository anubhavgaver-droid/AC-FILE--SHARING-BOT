# File Store Bot

Telegram file store bot: gated links (genlink / batch / custom batch), force subscribe,
Monetag ad verification, auto delete, protect content, multi-admin panel. MongoDB + Render.

## Folders
- plugins/        feature modules: links, fsub, verify, shortener, svcycle, linkcrypt, permalink
- redirector/     Vercel page for ♾ permanent links (see redirector/README.txt)
- webapp/         Telegram mini app

## Files (project root)
- bot.py          entry point (`python bot.py`), home page, About / Features
- config.py       settings + version
- db.py           MongoDB: users, links, settings, admins, fsub, deletes
- ui.py           shared helpers + admin filter
- admin.py        settings engine (toggles, timers, inputs), admins, stats, broadcast, ban, restart, log channel
- pages.py        the ONE Settings panel: 4 pages with Back / Next
- meta.py         settings metadata (timers + quick-pick values, labels)
- store_panel.py  page 3: File Store (channels, force sub, links, auto delete, sticker, protect)
- ads_panel.py    page 2: Mini App & Rewards
- verify_panel.py page 1: Verification (Add / Change / Remove, Monetag or Shortener)
- web.py          web server for Render + mini app API
- webapp/index.html  mini app (verify screen + rewards)

## Render environment variables
BOT_TOKEN=
OWNER_IDS=          (comma separated, full control; the older ADMIN_IDS also works)
MONGO_URI=
LINK_SECRET=        (REQUIRED for permanent links: any long random text; keep it forever)
DB_NAME=
MONETAG_ZONE_ID=
WEBAPP_URL=
PYTHON_VERSION=
TIMEZONE=          (optional, default Asia/Kolkata = India time; used for the midnight reset + log times)

Build: pip install -r requirements.txt     Start: python bot.py
More admins (same permissions as owners): Settings -> Admins -> Add Admin.
