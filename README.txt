PERMANENT LINK REDIRECTOR  (deploy on Vercel)
=============================================
1. Put index.html + vercel.json in your Vercel project (replace the old page) and redeploy.
2. Open index.html and edit the CONFIG block:
      BOT_API: "https://YOUR-SERVICE.onrender.com"     <- your Render service URL
   (the bot answers  <BOT_API>/bot.json  with the CURRENT bot username)
3. In the bot:  Settings -> 📁 File Store -> ♾ Permanent Link (ON) and 🌐 Redirector (your Vercel URL).
   Render must have LINK_SECRET set (any long random text, never change it).

If your bot gets banned / copyright-struck:
   a) make a new bot in BotFather
   b) Render -> change ONLY BOT_TOKEN  (keep MONGO_URI, DB_NAME, LINK_SECRET)
   c) add the new bot as admin in: DB channel, log channel, force-sub channels, batch source channels
   d) redeploy -> all permanent links now open the new bot. (Direct t.me/oldbot links stop working.)

Link format created by the bot:  https://YOUR-VERCEL-APP/?p=<payload>
The page also understands ?start=, #payload and /<payload>.
