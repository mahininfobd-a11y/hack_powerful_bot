import os
import re
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
from aiohttp import web
import asyncio

# --- কনফিগারেশন ---
BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"  # BotFather থেকে পাওয়া টোকেন
CHANNEL_USERNAME = "@YourChannelUsername"  # আপনার চ্যানেলের ইউজারনেম (@ সহ)

# চার্ট অনুযায়ী ডাটা লজিক (Transition Matrix Analysis)
PATTERNS = {
    0: {"next": 9, "type": "Big 🔴", "acc": "98%"},
    1: {"next": 2, "type": "Small 🟢", "acc": "97%"},
    2: {"next": 1, "type": "Small 🟢", "acc": "97%"},
    3: {"next": 0, "type": "Small 🟢", "acc": "97%"},
    4: {"next": 2, "type": "Small 🟢", "acc": "96%"},
    5: {"next": 2, "type": "Small 🟢", "acc": "99%"},
    6: {"next": 7, "type": "Big 🔴", "acc": "99%"},
    7: {"next": 5, "type": "Big 🔴", "acc": "98%"},
    8: {"next": 1, "type": "Small 🟢", "acc": "98%"},
    9: {"next": 0, "type": "Small 🟢", "acc": "98%"}
}

# ফোর্স সাবস্ক্রিপশন চেক
async def check_membership(user_id: int, context: ContextTypes.DEFAULT_TYPE) -> bool:
    try:
        member = await context.bot.get_chat_member(chat_id=CHANNEL_USERNAME, user_id=user_id)
        if member.status in ["member", "administrator", "creator"]:
            return True
    except Exception:
        return False
    return False

# /start কমান্ড
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not await check_membership(user_id, context):
        keyboard = [
            [InlineKeyboardButton("📢 Join Channel", url=f"https://t.me/{CHANNEL_USERNAME.replace('@', '')}")],
            [InlineKeyboardButton("✅ Check Joined", callback_data="check_join")]
        ]
        await update.message.reply_text(
            "⚠️ বটটি ব্যবহার করতে আগে আমাদের চ্যানেলে জয়েন করুন:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        return

    await update.message.reply_text(
        "👋 স্বাগতম! প্রেডিকশনের জন্য যেকোনো সংখ্যা (0-9) অথবা কম্বিনেশন (যেমন: 1/2, 5/2) লিখে পাঠান।"
    )

# মেসেজ হ্যান্ডলার
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not await check_membership(user_id, context):
        keyboard = [
            [InlineKeyboardButton("📢 Join Channel", url=f"https://t.me/{CHANNEL_USERNAME.replace('@', '')}")],
            [InlineKeyboardButton("✅ Check Joined", callback_data="check_join")]
        ]
        await update.message.reply_text(
            "⚠️ বট ব্যবহারের আগে চ্যানেলে জয়েন করা বাধ্যতামূলক!",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        return

    text = update.message.text.strip()
    digits = re.findall(r'\d', text)

    if not digits:
        await update.message.reply_text("❌ দয়া করে সঠিক সংখ্যা লিখুন (যেমন: 0 থেকে 9 অথবা 1/2)।")
        return

    last_digit = int(digits[-1])
    data = PATTERNS.get(last_digit, {"next": 0, "type": "Small 🟢", "acc": "95%"})

    response = (
        f"📊 **Analysis Result**\n\n"
        f"🎯 **Accuracy:** {data['acc']}\n"
        f"🔮 **Next Candle:** {data['type']}\n"
        f"🔢 **Number:** {data['next']}"
    )
    await update.message.reply_text(response, parse_mode="Markdown")

# Render Web Server (পোর্ট ওপেন রাখার জন্য)
async def web_server():
    app = web.Application()
    app.router.add_get("/", lambda req: web.Response(text="Bot is running!"))
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.environ.get("PORT", 8080))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()

async def main():
    await web_server()
    application = ApplicationBuilder().token(BOT_TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    await application.run_polling()

if __name__ == "__main__":
    asyncio.run(main())
