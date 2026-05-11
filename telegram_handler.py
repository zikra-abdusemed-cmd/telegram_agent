import os
import asyncio
import random

from telethon import TelegramClient, events
from dotenv import load_dotenv

from ai import generate_reply
from memory import add_message, get_conversation

load_dotenv()

# -------------------------
# CONFIG
# -------------------------
API_ID = int(os.getenv("API_ID"))
API_HASH = os.getenv("API_HASH")

REPLY_DELAY_MIN = int(os.getenv("REPLY_DELAY_MIN", 3))
REPLY_DELAY_MAX = int(os.getenv("REPLY_DELAY_MAX", 8))

# -------------------------
# CLIENT
# -------------------------
client = TelegramClient(
    "sessions/userbot",
    API_ID,
    API_HASH
)

TARGET_CHAT_ID = None


# -------------------------
# CHAT SELECTOR (FIXED)
# -------------------------
async def choose_chat():

    global TARGET_CHAT_ID

    print("\nLoading recent chats...\n")

    dialogs = await client.get_dialogs(limit=100)

    # sort by real last activity
    dialogs.sort(key=lambda d: d.date or 0, reverse=True)

    print("\nRECENT CHATS (LATEST FIRST):\n")

    for i, d in enumerate(dialogs):

        chat_type = "USER" if d.is_user else "GROUP" if d.is_group else "CHANNEL"

        name = d.name or "Unknown"

        print(f"[{i}] {name} | {chat_type} | {d.date} | {d.id}")

    choice = int(input("\nSelect chat number: "))

    TARGET_CHAT_ID = int(dialogs[choice].id)

    print("\nSelected Chat:")
    print(dialogs[choice].name)
    print("Chat ID:", TARGET_CHAT_ID)


# -------------------------
# HANDLER (FIXED FILTER)
# -------------------------
@client.on(events.NewMessage(incoming=True))
async def handler(event):

    print("\n1 EVENT RECEIVED:", event.chat_id)

    # ✅ SIMPLE RELIABLE FILTER (NO ENTITY CONVERSION)
    if int(event.chat_id) != int(TARGET_CHAT_ID):
        return

    print("2 correct chat")

    try:
        print("3 saving memory")
        add_message(event.chat_id, "User", event.raw_text)

        print("4 loading conversation")
        conversation = get_conversation(event.chat_id)

        print("5 calling AI")

        reply = generate_reply(conversation)

        print("6 AI DONE:", reply)

        # optional human delay
        await asyncio.sleep(random.randint(REPLY_DELAY_MIN, REPLY_DELAY_MAX))

        print("7 sending reply")

        await event.reply(reply)

        print("8 SENT OK")

    except Exception as e:
        print("🔥 ERROR:", repr(e))


# -------------------------
# START
# -------------------------
async def main():

    await client.start()

    print("Telegram AI Userbot Running")

    await choose_chat()

    print("Listening for messages...\n")

    await client.run_until_disconnected()


def start():
    with client:
        client.loop.run_until_complete(main())