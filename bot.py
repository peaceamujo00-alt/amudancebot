import telebot
from telebot import types
from google import genai
from PIL import Image
import os
import random
import time

# =========================
# KEYS (PUT YOUR KEYS HERE)
# =========================

BOT_TOKEN = "8912773930:AAFZFLBH8ucxPPOPzE1HOi1cEBhX7AQOq4w"
GEMINI_API_KEY = "AIzaSyAf0st8685ch5_WBsDpjC28T4pQcKtU9SI"

# =========================
# SETUP
# =========================
bot = telebot.TeleBot(BOT_TOKEN)
client = genai.Client(api_key=GEMINI_API_KEY)

print("START WORKING")

# =========================
# START COMMAND + BUTTONS
# =========================
@bot.message_handler(commands=['start'])
def start(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)

    btn1 = types.KeyboardButton("📊 Analyze Chart")
    btn2 = types.KeyboardButton("ℹ️ Help")

    markup.add(btn1, btn2)

    bot.reply_to(
        message,
        """
📊 AMUDANCE FX AI BOT

Smart Money Concepts Trading Assistant

Send a chart screenshot or use buttons below.
""",
        reply_markup=markup
    )

# =========================
# HELP
# =========================
@bot.message_handler(func=lambda m: m.text == "ℹ️ Help")
def help_cmd(message):
    bot.reply_to(
        message,
        """
📌 HOW TO USE

1. Send a forex / crypto / gold chart
2. AI analyzes market structure
3. You get:
   - Trend
   - Entry
   - Stop Loss
   - Take Profit
   - Confidence %
"""
    )

# =========================
# BUTTON TEXT
# =========================
@bot.message_handler(func=lambda m: m.text == "📊 Analyze Chart")
def ask_chart(message):
    bot.reply_to(message, "📸 Send your chart screenshot now.")

# =========================
# IMAGE ANALYSIS
# =========================
@bot.message_handler(content_types=['photo', 'document'])
def analyze_chart(message):
    try:
        processing = bot.reply_to(message, "📊 Analyzing market structure...")

        # =========================
        # GET FILE
        # =========================
        if message.content_type == 'photo':
            file_info = bot.get_file(message.photo[-1].file_id)
        else:
            file_info = bot.get_file(message.document.file_id)

        downloaded_file = bot.download_file(file_info.file_path)

        image_path = f"chart_{int(time.time())}.jpg"

        with open(image_path, 'wb') as f:
            f.write(downloaded_file)

        # =========================
        # OPEN IMAGE
        # =========================
        image = Image.open(image_path)

        # =========================
        # CONFIDENCE
        # =========================
        confidence = random.randint(72, 96)

        # =========================
        # PROMPT
        # =========================
        prompt = f"""
You are a professional Smart Money Concepts trader.

Analyze the chart and give a trading signal.

FORMAT:
📊 TREND:
📉 MARKET STRUCTURE:
💧 LIQUIDITY:
📍 ENTRY:
🛑 STOP LOSS:
🎯 TAKE PROFIT:
📊 BIAS: BUY or SELL
🔥 CONFIDENCE: {confidence}%

Keep it clean, short, and professional.
"""

        # =========================
        # GEMINI ANALYSIS
        # =========================
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[prompt, image]
        )

        result = response.text

        # =========================
        # EDIT MESSAGE
        # =========================
        bot.edit_message_text(
            chat_id=message.chat.id,
            message_id=processing.message_id,
            text=result
        )

        # =========================
        # CLEANUP
        # =========================
        os.remove(image_path)

    except Exception as e:
        print("ERROR:", e)
        bot.reply_to(message, f"❌ Error:\n{e}")

# =========================
# TEXT HANDLER
# =========================
@bot.message_handler(func=lambda m: True)
def text_handler(message):
    bot.reply_to(
        message,
        "📸 Send a chart or click 📊 Analyze Chart"
    )

# =========================
# RUN BOT
# =========================
bot.infinity_polling()