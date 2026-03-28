import requests
import time

# 🔐 Apna bot token yaha daalo (BotFather se)
BOT_TOKEN = "7948271703:AAGOIR5V-NifB3sWzno0QM4jjsOslpUQQ2E"

BASE_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"
API_URL = "https://new-num-info.vercel.app/?key=haque&number="


# 📩 Send Message
def send_message(chat_id, text):
    try:
        r = requests.post(BASE_URL + "/sendMessage", data={
            "chat_id": chat_id,
            "text": text,
            "parse_mode": "HTML"
        })
        return r.json()
    except:
        return {}


# ✏️ Edit Message
def edit_message(chat_id, message_id, text):
    try:
        requests.post(BASE_URL + "/editMessageText", data={
            "chat_id": chat_id,
            "message_id": message_id,
            "text": text,
            "parse_mode": "HTML"
        })
    except:
        pass


# 🔍 Lookup Function
def lookup(chat_id, number):
    finding = send_message(
        chat_id,
        f"🔎 <b>Searching...</b>\n\n📱 Number: <code>{number}</code>\n⏳ Please wait..."
    )

    message_id = finding.get("result", {}).get("message_id")
    if not message_id:
        return

    try:
        api = requests.get(API_URL + number, timeout=10).json()

        if api.get("status") == "success" and api.get("results"):
            records = api["results"]
            search_time = api.get("search_time", "N/A")

            # Duplicate remove
            seen = set()
            unique = []
            for r in records:
                rid = r.get("id", "")
                if rid not in seen:
                    seen.add(rid)
                    unique.append(r)

            result = f"✅ <b>Found {len(unique)} Record(s)</b> | ⏱ {search_time}\n"
            result += "━━━━━━━━━━━━━━\n\n"

            for i, r in enumerate(unique, 1):
                result += f"<b>#{i}</b>\n"
                result += f"📱 <b>Mobile:</b> <code>{r.get('mobile', number)}</code>\n"

                if r.get('name'):
                    result += f"👤 <b>Name:</b> {r['name']}\n"
                if r.get('fname'):
                    result += f"👨‍👩‍👦 <b>Relative:</b> {r['fname']}\n"
                if r.get('address'):
                    result += f"🏠 <b>Address:</b> {r['address']}\n"
                if r.get('alt'):
                    result += f"📞 <b>Alt:</b> <code>{r['alt']}</code>\n"
                if r.get('circle'):
                    result += f"📡 <b>Circle:</b> {r['circle']}\n"
                if r.get('email'):
                    result += f"📧 <b>Email:</b> {r['email']}\n"

                result += "\n━━━━━━━━━━━━━━\n\n"

        else:
            result = (
                "❌ <b>No Data Found</b>\n\n"
                f"Number: <code>{number}</code>\n"
                "━━━━━━━━━━━━━━"
            )

    except requests.exceptions.Timeout:
        result = "⏱️ <b>Timeout</b>\nTry again later."
    except Exception as e:
        result = f"⚠️ <b>Error</b>\n<code>{str(e)[:100]}</code>"

    edit_message(chat_id, message_id, result)


# 🤖 Main Bot Loop
def main():
    offset = 0
    print("Bot Running...")

    while True:
        try:
            r = requests.get(
                BASE_URL + "/getUpdates",
                params={"offset": offset, "timeout": 30},
                timeout=35
            )
            data = r.json()
        except:
            time.sleep(2)
            continue

        if not data.get("ok"):
            time.sleep(2)
            continue

        for update in data["result"]:
            offset = update["update_id"] + 1

            if "message" not in update:
                continue

            msg = update["message"]
            chat_id = msg["chat"]["id"]
            text = msg.get("text", "").strip()

            # /start command
            if text == "/start":
                send_message(
                    chat_id,
                    "👋 <b>Welcome</b>\n\nUse:\n<code>/number 9876543210</code>"
                )

            # /number command
            elif text.startswith("/number"):
                parts = text.split()

                if len(parts) == 2 and parts[1].isdigit() and len(parts[1]) == 10:
                    lookup(chat_id, parts[1])
                else:
                    send_message(
                        chat_id,
                        "⚠️ Format:\n<code>/number 9876543210</code>"
                    )

        time.sleep(1)


# 🚀 Start bot
if _name_ == "_main_":
    main()
