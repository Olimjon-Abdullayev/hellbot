from telethon.sync import TelegramClient
from telethon.sessions import StringSession

print("⚙️ TELEGRAM SESSION GENERATOR ⚙️")

API_ID = int(input("Enter your API_ID: "))
API_HASH = input("Enter your API_HASH: ")

with TelegramClient(StringSession(), API_ID, API_HASH) as client:
    me = client.get_me()  # <-- sync version (no await)
    print(f"\n✅ Logged in as: {me.first_name}")
    print("\n🔐 Your SESSION string (keep it secret!):\n")
    print(client.session.save())
