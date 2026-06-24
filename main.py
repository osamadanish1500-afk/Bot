import time
import asyncio
import aiohttp
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# 🔑 KEYS
BOT_TOKEN = "8616609852:AAErPsqEar-rZ9n9B0wRJtmbTUc1WJR3je4"
PEXELS_API_KEY = "Ht5cZnvNXcT1cc7fayHOGW8pAe0a3ALVyZ3rMYsCMtrQ3cXXJ4w3fC8A"

PEXELS_URL = "https://api.pexels.com/v1/search"

# 👤 User limit storage
user_data = {}
DAILY_LIMIT = 50

# ✔️ Reset + check limit
def check_limit(user_id):
    today = time.strftime("%Y-%m-%d")

    if user_id not in user_data:
        user_data[user_id] = {
            "date": today,
            "count": 0
        }

    if user_data[user_id]["date"] != today:
        user_data[user_id] = {
            "date": today,
            "count": 0
        }

    if user_data[user_id]["count"] >= DAILY_LIMIT:
        return False

    user_data[user_id]["count"] += 1
    return True


# /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 سلام!\n"
        "نوم ولیکه او عکسونه ترلاسه کړه\n\n"
        "📌 ورځ کې 2 searches اجازه"
    )


# Main handler
async def handle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    text = update.message.text.strip()

    if text.startswith("/"):
        return

    if not check_limit(user_id):
        await update.message.reply_text(
            "❌ د نن ورځې limit ختم شو\nسبا بیا کوشش وکړه"
        )
        return

    await update.message.reply_text("🔎 عکسونه لټول کېږي...")

    headers = {
        "Authorization": PEXELS_API_KEY
    }

    params = {
        "query": text,
        "per_page": 10   # ټول 10 عکسونه راوړي
    }

    try:
        timeout = aiohttp.ClientTimeout(total=30)

        async with aiohttp.ClientSession(
            headers=headers,
            timeout=timeout
        ) as session:

            async with session.get(
                PEXELS_URL,
                params=params
            ) as response:

                if response.status != 200:
                    await update.message.reply_text(
                        f"❌ API Error: {response.status}"
                    )
                    return

                data = await response.json()

        photos = data.get("photos", [])

        if not photos:
            await update.message.reply_text(
                "❌ عکس پیدا نشو"
            )
            return

        sent = 0

        for photo in photos:

            try:
                img = photo["src"].get("large2x")

                if not img:
                    continue

                await update.message.reply_photo(
                    photo=img
                )

                sent += 1
                await asyncio.sleep(0.5)

            except Exception as e:
                print("SEND ERROR:", e)

        if sent == 0:
            await update.message.reply_text(
                "❌ عکسونه ونه لېږل شول"
            )

    except Exception as e:
        print("ERROR:", e)
        await update.message.reply_text(
            "❌ ستونزه رامنځته شوه"
        )


# Bot setup
app = (
    Application.builder()
    .token(BOT_TOKEN)
    .build()
)

app.add_handler(
    CommandHandler("start", start)
)

app.add_handler(
    MessageHandler(
        filters.TEXT & ~filters.COMMAND,
        handle
    )
)

print("Bot is running...")
app.run_polling()
