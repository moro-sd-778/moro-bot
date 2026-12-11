from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes
from telegram.request import HTTPXRequest
import random, requests, re, os
from flask import Flask
from threading import Thread

TOKEN = os.environ.get("TOKEN")
app_flask = Flask(__name__)

@app_flask.route('/')
def home():
    return "MORO BOT IS RUNNING"

def run_flask():
    port = int(os.environ.get("PORT", 10000))
    app_flask.run(host="0.0.0.0", port=port)

HEADERS = {"User-Agent": "Mozilla/5.0"}

def get_real_numbers():
    try:
        r = requests.get("https://receive-sms-free.cc/", timeout=15, headers=HEADERS)
        found = re.findall(r"\+1\s?\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}", r.text)
        numbers = []
        for n in found:
            clean = re.sub(r"\D", "", n)
            if len(clean) == 11 and clean.startswith("1"):
                full = "+" + clean
                if full not in numbers:
                    numbers.append(full)
        return numbers[:10]
    except:
        return []

def fetch_code(number):
    try:
        clean = number.replace('+','').replace(' ','')
        url = f"https://receive-sms-free.cc/Free-USA-Phone-Number/{clean}/"
        r = requests.get(url, timeout=15, headers=HEADERS)
        codes = re.findall(r"WhatsApp.*?(\d{4,6})", r.text, re.IGNORECASE | re.DOTALL)
        if codes:
            return codes[0]
        codes2 = re.findall(r"\b\d{6}\b", r.text)
        return codes2[0] if codes2 else None
    except:
        return None

def get_keyboard(country, num):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📋 انسخ الرقم", callback_data=f"copy_{num}")],
        [InlineKeyboardButton("🔑 Check Code", callback_data=f"check_{num}")],
        [InlineKeyboardButton("🔄 رقم تاني شغال", callback_data=f"change_{country}")],
        [InlineKeyboardButton("🔙 Back", callback_data="home")],
    ])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    kb = InlineKeyboardMarkup([[InlineKeyboardButton("🇺🇸 USA - أرقام حقيقية", callback_data="num_USA")]])
    await update.message.reply_text("👋 Welcome to MORO NUMBERS\n\n🆓 أرقام حقيقية من الموقع:", reply_markup=kb)

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    data = q.data
    if data == "home":
        kb = InlineKeyboardMarkup([[InlineKeyboardButton("🇺🇸 USA - أرقام حقيقية", callback_data="num_USA")]])
        await q.edit_message_text("👋 Welcome to MORO NUMBERS", reply_markup=kb)
        return
    if data.startswith("num_") or data.startswith("change_"):
        await q.edit_message_text("⏳ جاري جلب رقم شغال من الموقع...")
        numbers = get_real_numbers()
        if not numbers:
            await q.edit_message_text("❌ الموقع ما رد، جرب تاني", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="home")]]))
            return
        new_num = random.choice(numbers)
        await q.edit_message_text(f"🔵 رقم شغال:\n`{new_num}`\n\n👆 دوس على الرقم عشان يتنسخ", reply_markup=get_keyboard("USA", new_num), parse_mode="Markdown")
        return
    if data.startswith("copy_"):
        num = data.replace("copy_", "")
        await context.bot.send_message(chat_id=q.message.chat.id, text=f"`{num}`", parse_mode="Markdown")
        return
    if data.startswith("check_"):
        num = data.replace("check_", "")
        code = fetch_code(num)
        if code:
            await context.bot.send_message(chat_id=q.message.chat.id, text=f"✅ الكود:\n`{code}`", parse_mode="Markdown")
        else:
            await q.answer("⏳ لسه ما وصل، استنى دقيقة", show_alert=True)
        return

Thread(target=run_flask, daemon=True).start()
request = HTTPXRequest(connect_timeout=60, read_timeout=60)
app = ApplicationBuilder().token(TOKEN).request(request).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(button))
print("Bot is running...")
app.run_polling()
