import os
import re
import requests
from flask import Flask
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

TOKEN = os.getenv("BOT_TOKEN", "PUT_YOUR_TOKEN_HERE")
PORT = int(os.environ.get("PORT", 10000))

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
}

app = Flask(__name__)

@app.route("/")
def home():
    return "Bot is Live!"

@app.route("/health")
def health():
    return "OK", 200

def get_real_numbers():
    urls = [
        "https://receive-smss.com/",
        "https://receive-smss.com/free-usa-phone-number/",
        "https://www.receive-sms-free.cc/",
        "https://receive-sms-free.cc/",
        "https://receive-sms.com/",
        "https://smsreceivefree.com/",
        "https://receive-sms-online.info/",
        "https://www.freephonenum.com/",
        "https://receive-sms.cc/",
        "https://getfreesmsnumber.com/",
        "https://sms24.me/",
        "https://receive-sms-online.com/",
    ]
    all_numbers = []
    for url in urls:
        try:
            r = requests.get(url, timeout=12, headers=HEADERS)
            found = re.findall(r"\+1\s?\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}", r.text)
            for n in found:
                clean = re.sub(r"\D", "", n)
                if len(clean) == 11 and clean.startswith("1"):
                    full = "+" + clean
                    if full not in all_numbers:
                        all_numbers.append(full)
            # لو لقينا 5 أرقام كفاية، نقيف
            if len(all_numbers) >= 10:
                break
        except:
            continue
    return all_numbers[:10]

def get_sms(number):
    clean = re.sub(r"\D", "", number)
    tries = [
        f"https://receive-smss.com/sms/{clean}/",
        f"https://receive-sms-free.cc/Free-USA-Phone-Number/{clean}/",
        f"https://receive-sms.com/sms/{clean}/",
    ]
    for url in tries:
        try:
            r = requests.get(url, timeout=15, headers=HEADERS)
            codes = re.findall(r"\b\d{4,6}\b", r.text)
            # فلترة الأرقام الما منطقية
            codes = [c for c in codes if c not in ["2024", "2025", "2026"]]
            if codes:
                return codes[:5]
        except:
            continue
    return []

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("🇺🇸 USA", callback_data="country_USA")],
        [InlineKeyboardButton("🇬🇧 UK", callback_data="country_UK")],
    ]
    await update.message.reply_text(
        "👋 اهلا بيك في بوت الأرقام\n\nاختر الدولة:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data.startswith("country_"):
        await query.edit_message_text("⏳ جاري جلب الأرقام من 12 موقع...")
        numbers = get_real_numbers()
        if not numbers:
            keyboard = [[InlineKeyboardButton("🔙 Back", callback_data="back")]]
            await query.edit_message_text(
                "❌ الموقع ما رد، جرب تاني",
                reply_markup=InlineKeyboardMarkup(keyboard)
            )
            return
        keyboard = []
        for n in numbers:
            keyboard.append([InlineKeyboardButton(n, callback_data=f"num_{n}")])
        keyboard.append([InlineKeyboardButton("🔙 Back", callback_data="back")])
        await query.edit_message_text(
            "📱 اختر رقم:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif data.startswith("num_"):
        number = data.replace("num_", "")
        await query.edit_message_text(f"⏳ جاري جلب رسائل {number}...")
        msgs = get_sms(number)
        if not msgs:
            keyboard = [
                [InlineKeyboardButton("🔄 تحديث", callback_data=f"num_{number}")],
                [InlineKeyboardButton("🔙 Back", callback_data="back")]
            ]
            await query.edit_message_text(
                f"📱 الرقم: {number}\n\nلا توجد رسائل بعد، دوس تحديث",
                reply_markup=InlineKeyboardMarkup(keyboard)
            )
            return
        text = f"📱 الرقم: {number}\n\n📩 الرسائل:\n" + "\n".join([f"• {m}" for m in msgs])
        keyboard = [
            [InlineKeyboardButton("🔄 تحديث", callback_data=f"num_{number}")],
            [InlineKeyboardButton("🔙 Back", callback_data="back")]
        ]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard))

    elif data == "back":
        keyboard = [
            [InlineKeyboardButton("🇺🇸 USA", callback_data="country_USA")],
            [InlineKeyboardButton("🇬🇧 UK", callback_data="country_UK")],
        ]
        await query.edit_message_text(
            "👋 اهلا بيك في بوت الأرقام\n\nاختر الدولة:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

def main():
    application = Application.builder().token(TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(button_handler))

    import threading
    threading.Thread(target=lambda: app.run(host="0.0.0.0", port=PORT), daemon=True).start()

    print("Bot Started...")
    application.run_polling()

if __name__ == "__main__":
    main()
