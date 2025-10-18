import os
import asyncio
import time
from datetime import datetime
from telethon import TelegramClient, events
from telethon.sessions import StringSession

# =========== CONFIG ===========
API_ID = 28910181   # replace with your API_ID
API_HASH = "809053ed150802e1d1148859ea3c9304"  # replace with your API_HASH
SESSION = "1ApWapzMBu6eF_1KFYkKhni97_sE8FkdaWAXPG_15heNMF127KAmTTnLzObkcT1akGqkRclqKwqOHE43-NQXarE_Jy03Vo66e7H7k_ClAhpmIVsXLy-nuFbYqP9SBAT33f_oYdK2xvWhuLMaH_5BlslqHo_F7m2R2s0iFjwURLTKIKOLgcfsW72iGqOcan5sKgulEMFGX31cMnmIhm41sUAJ5nBprbijnjPxEwN_gDtke152xbxaHHlPJH0AYX3RqUtHTSFsYfYO9Ml6sIoSPoycy5hxAdYpBoHp5Q-DW65PQvo20xSzAHDoSjU89DdPkSRHH8tMcaoWL1J8KAVe1pT4P_i5XSrs="
CMD_PREFIX = "."  # the prefix for commands
# ==============================

client = TelegramClient(StringSession(SESSION), API_ID, API_HASH)

AFK = {"enabled": False, "since": None, "reason": None}
LAST_REPLY = {}
AFK_RATE_SECONDS = 60


def human_time(dt):
    if not dt:
        return "just now"
    delta = datetime.utcnow() - dt
    s = int(delta.total_seconds())
    if s < 60:
        return f"{s}s"
    m, s = divmod(s, 60)
    if m < 60:
        return f"{m}m {s}s"
    h, m = divmod(m, 60)
    return f"{h}h {m}m"


@client.on(events.NewMessage(outgoing=True, pattern=f"^{CMD_PREFIX}help$"))
async def help_cmd(event):
    text = (
        f"**💡 Telethon Simple Userbot**\n\n"
        f"{CMD_PREFIX}help — show this help\n"
        f"{CMD_PREFIX}ping — check latency\n"
        f"{CMD_PREFIX}afk [reason] — enable AFK mode\n"
        f"{CMD_PREFIX}back — disable AFK\n"
        f"{CMD_PREFIX}animate <text> — animated text\n"
    )
    await event.edit(text)


@client.on(events.NewMessage(outgoing=True, pattern=f"^{CMD_PREFIX}ping$"))
async def ping(event):
    start = time.perf_counter()
    msg = await event.edit("🏓 Pinging...")
    end = time.perf_counter()
    ms = int((end - start) * 1000)
    await msg.edit(f"Pong! `{ms}ms`")


@client.on(events.NewMessage(outgoing=True, pattern=f"^{CMD_PREFIX}afk( .+)?$"))
async def afk(event):
    reason = (event.pattern_match.group(1) or "").strip()
    AFK.update({"enabled": True, "since": datetime.utcnow(), "reason": reason})
    text = "😴 AFK mode enabled"
    if reason:
        text += f" — {reason}"
    await event.edit(text)


@client.on(events.NewMessage(outgoing=True, pattern=f"^{CMD_PREFIX}back$"))
async def back(event):
    if not AFK["enabled"]:
        await event.edit("You weren't AFK.")
        return
    duration = human_time(AFK["since"])
    AFK.update({"enabled": False, "since": None, "reason": None})
    await event.edit(f"👋 Back online (AFK for {duration})")


@client.on(events.NewMessage(outgoing=True, pattern=f"^{CMD_PREFIX}animate (.+)$"))
async def animate(event):
    text = event.pattern_match.group(1)
    frames = [text[:i] for i in range(1, len(text) + 1)]
    frames += [text + ".", text + "..", text + "...", "✨ " + text + " ✨", "⚡ " + text + " ⚡"]
    msg = await event.edit("...")
    for f in frames:
        await asyncio.sleep(0.25)
        await msg.edit(f)


@client.on(events.NewMessage(incoming=True))
async def afk_reply(event):
    if not AFK["enabled"]:
        return
    is_pm = event.is_private
    mentioned = event.message.mentioned or (event.is_group and event.message.is_reply)
    if not (is_pm or mentioned):
        return

    chat_id = event.chat_id
    now = time.time()
    if LAST_REPLY.get(chat_id, 0) + AFK_RATE_SECONDS > now:
        return
    LAST_REPLY[chat_id] = now

    since = human_time(AFK["since"])
    reason = AFK["reason"]
    text = f"I'm AFK ({since})"
    if reason:
        text += f" — {reason}"
    await event.reply(text)


async def main():
    me = await client.get_me()
    print(f"✅ Logged in as: {me.first_name} (@{me.username})")
    print("Bot is now running. Type .help in any chat.")


with client:
    client.loop.run_until_complete(main())
    client.run_until_disconnected()
