import os
import telebot
from telebot import types

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = os.getenv("ADMIN_ID")

bot = telebot.TeleBot(TOKEN)

BOOK_TITLE = "Hojii Online fi Bilbilaan Galii Argachuu"
BOOK_PRICE = "150 Birr"
CBE_ACCOUNT = "1000433352468 (Henok Teshome)"

def main_menu():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    btn1 = types.KeyboardButton("📚 Kitaaba Ilaali & Bitadhu")
    btn2 = types.KeyboardButton("💳 Kaffaltii fi Ragaa")
    btn3 = types.KeyboardButton("☎️ Nu Qunnamaa")
    btn4 = types.KeyboardButton("❓ Gargaarsa")
    markup.add(btn1, btn2, btn3, btn4)
    return markup

@bot.message_handler(commands=['myid'])
def send_my_id(message):
    bot.reply_to(message, f"Telegram ID keessan: `{message.from_user.id}`", parse_mode="Markdown")

@bot.message_handler(commands=['start'])
def start(message):
    text = (
        f"Baga nagaan dhuftan {message.from_user.first_name}! 📚\n\n"
        "Oromo Wisdom Book Store\n"
        "Kitaabota Afaan Oromoo argachuuf fi bitachuuf nu hordofaa.\n\n"
        "Menu irraa filannoo keessan filadhaa 👇"
    )
    bot.send_message(message.chat.id, text, reply_markup=main_menu())

@bot.message_handler(func=lambda m: m.text == "📚 Kitaaba Ilaali & Bitadhu")
def show_book(message):
    text = (
        f"📖 *{BOOK_TITLE}*\n\n"
        "Kitaabni kun afaan Oromootiin qophaa'e, hojii online fi bilbilaan galii argachuu irratti qajeelfama guutuu of keessatti qabata.\n\n"
        f"💰 *Gatii:* {BOOK_PRICE}\n\n"
        "Bituuf:\n"
        "1️⃣ Kaffaltii CBE Birr irratti raawwadhaa\n"
        "2️⃣ Screenshot ragaa kaffaltii asitti nuuf ergaa\n"
        "3️⃣ Erga mirkanaa'ee booda PDF isiniif ergina."
    )
    bot.reply_to(message, text, parse_mode="Markdown")

@bot.message_handler(func=lambda m: m.text == "💳 Kaffaltii fi Ragaa")
def payment_info(message):
    text = (
        "💳 *Ragaa Kaffaltii fi Lakkoofsa Herrega*\n\n"
        f"Lakkoofsa CBE Birr: `{CBE_ACCOUNT}`\n"
        f"Gatii: *{BOOK_PRICE}*\n\n"
        "📸 Kaffaltii erga raawwattanii booda, screenshot ragaa kaffaltii asitti nuuf ergaa.\n"
        "Erga kaffaltiin mirkanaa'ee booda kitaaba PDF isiniif ergina.\n\n"
        "Galatoomaa! 🙏"
    )
    bot.reply_to(message, text, parse_mode="Markdown")

@bot.message_handler(func=lambda m: m.text == "☎️ Nu Qunnamaa")
def contact_us(message):
    bot.reply_to(
        message,
        "Nu qunnamuuf:\n"
        "📩 Telegram: @oromowisdomofficial\n"
        "📞 CBE Birr: 1000433352468 (Henok Teshome)"
    )

@bot.message_handler(func=lambda m: m.text == "❓ Gargaarsa" or m.text == "/help")
def help_cmd(message):
    bot.reply_to(
        message,
        "Gargaarsaaf:\n"
        "1. '📚 Kitaaba Ilaali & Bitadhu' tuqi\n"
        "2. Kaffaltii CBE Birr raawwadhu\n"
        "3. Screenshot nuuf ergi\n\n"
        "Nu qunnamaa: @oromowisdomofficial"
    )

@bot.message_handler(content_types=['photo', 'document'])
def handle_receipt(message):
    user = message.from_user
    caption = (
        f"🧾 *Ragaa Kaffaltii Haaraa*\n\n"
        f"👤 Maqaa: {user.first_name}\n"
        f"🔗 Username: @{user.username if user.username else 'Hin qabu'}\n"
        f"🆔 User ID: `{user.id}`"
    )
    bot.reply_to(
        message,
        "✅ Ragaan kaffaltii keessan nuuf galeera!\n"
        "Yeroo gabaabaa keessatti mirkanaa'ee kitaaba PDF isiniif ergina.\n"
        "Galatoomaa! 🙏"
    )
    if ADMIN_ID:
        try:
            bot.forward_message(int(ADMIN_ID), message.chat.id, message.message_id)
            bot.send_message(int(ADMIN_ID), caption, parse_mode="Markdown")
        except Exception as e:
            print(f"Admin forward error: {e}")

@bot.message_handler(func=lambda message: True)
def fallback(message):
    bot.reply_to(
        message,
        "Maaloo menu irraa filannoo filadhaa armaan gadii 👇",
        reply_markup=main_menu()
    )

print("Bot hoji irra jira...")

import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")

def run_health_server():
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(("0.0.0.0", port), HealthHandler)
    server.serve_forever()

threading.Thread(target=run_health_server, daemon=True).start()

bot.infinity_polling(timeout=10, long_polling_timeout=5)
