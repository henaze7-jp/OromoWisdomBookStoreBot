import os
import threading
import telebot
from telebot import types
from http.server import BaseHTTPRequestHandler, HTTPServer

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = os.getenv("ADMIN_ID")
CBE_ACCOUNT = "1000433352468 (Henok Teshome)"

bot = telebot.TeleBot(TOKEN)

# 📚 የመጻሕፍት ዝርዝር
# ቀጣይ ሳምንት አዲስ መጽሐፍ ለመጨመር ከ "2": { ... } በታች ሌላ "3": { ... } ብለው ይጨምሩ
BOOKS = {
    "1": {
        "title": "Hojii Online fi Bilbilaan Galii Argachuu",
        "price": "150 Birr",
        "file_id": os.getenv("PDF_FILE_ID_1", "")
    },
    "2": {
        "title": "Kitaaba Lammaffaa (Maqaa Kitaabaa)",
        "price": "150 Birr",
        "file_id": os.getenv("PDF_FILE_ID_2", "")
    },
}

# ደንበኛው የመረጠውን መጽሐፍ ለማስታወስ
user_selected_book = {}


def main_menu():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    btn1 = types.KeyboardButton("📚 Kitaaba Ilaali & Bitadhu")
    btn2 = types.KeyboardButton("💳 Kaffaltii fi Ragaa")
    btn3 = types.KeyboardButton("📞 Nu Qunnamaa")
    btn4 = types.KeyboardButton("❓ Gargaarsa")
    markup.add(btn1, btn2, btn3, btn4)
    return markup


@bot.message_handler(commands=['myid'])
def send_my_id(message):
    bot.reply_to(message, f"Telegram ID keessan: {message.from_user.id}")


@bot.message_handler(commands=['start'])
def start(message):
    text = (
        f"👋 Baga nagaan dhufte {message.from_user.first_name}! 📚\n\n"
        "Oromo Wisdom Book Store\n"
        "Kitaabota Afaan Oromoo argachuuf fi bitachuuf nu hordofaa.\n\n"
        "Menu irraa filannoo keessan filadhaa 👇"
    )
    bot.send_message(message.chat.id, text, reply_markup=main_menu())


@bot.message_handler(func=lambda m: m.text == "📚 Kitaaba Ilaali & Bitadhu")
def list_books(message):
    markup = types.InlineKeyboardMarkup(row_width=1)
    for key, book in BOOKS.items():
        markup.add(types.InlineKeyboardButton(f"📘 {book['title']}", callback_data=f"book_{key}"))
    bot.reply_to(message, "📚 Kitaabota argaman keessaa kan barbaadde filadhu:", reply_markup=markup)


@bot.callback_query_handler(func=lambda call: True)
def book_callback(call):
    if call.data.startswith("book_"):
        key = call.data.replace("book_", "")
        book = BOOKS.get(key)
        if not book:
            bot.answer_callback_query(call.id, "Kitaabni kun hin argamne.")
            return

        user_selected_book[call.from_user.id] = key

        text = (
            f"📘 *{book['title']}*\n\n"
            f"💰 *Gatii:* {book['price']}\n\n"
            f"Bituuf:\n"
            f"1️⃣ Kaffaltii CBE Birr irratti raawwadhaa\n"
            f"2️⃣ Screenshot ragaa kaffaltii asitti nuuf ergaa\n"
            f"3️⃣ Erga mirkanaa'ee booda PDF isiniif ergina.\n\n"
            f"Lakkoofsa CBE Birr: {CBE_ACCOUNT}"
        )
        bot.send_message(call.message.chat.id, text, parse_mode="Markdown")
        bot.answer_callback_query(call.id)


@bot.message_handler(func=lambda m: m.text == "💳 Kaffaltii fi Ragaa")
def payment_info(message):
    key = user_selected_book.get(message.from_user.id)
    if key and key in BOOKS:
        book = BOOKS[key]
        title_line = f"📘 Kitaaba filatame: *{book['title']}*\n"
        price_line = f"Gatii: *{book['price']}*\n\n"
    else:
        title_line = ""
        price_line = "Gatii: *150 Birr* (yoo kitaaba filachuu irraanfatte)\n\n"

    text = (
        "💳 *Ragaa Kaffaltii fi Lakkoofsa Herrega*\n\n"
        f"{title_line}"
        f"Lakkoofsa CBE Birr: {CBE_ACCOUNT}\n"
        f"{price_line}"
        "📸 Kaffaltii erga raawwattanii booda, screenshot ragaa kaffaltii asitti nuuf ergaa.\n"
        "Erga kaffaltiin mirkanaa'ee booda kitaaba PDF isiniif ergina.\n\n"
        "Galatoomaa! 🙏"
    )
    bot.reply_to(message, text, parse_mode="Markdown")


@bot.message_handler(func=lambda m: m.text == "📞 Nu Qunnamaa")
def contact_us(message):
    bot.reply_to(
        message,
        "📞 Nu qunnamuuf:\n"
        "📩 Telegram: @oromowisdomofficial\n"
        "🏦 CBE Birr: 1000433352468 (Henok Teshome)"
    )


@bot.message_handler(func=lambda m: m.text == "❓ Gargaarsa" or m.text == "/help")
def help_cmd(message):
    bot.reply_to(
        message,
        "Gargaarsaaf:\n"
        "1. 📚 'Kitaaba Ilaali & Bitadhu' tuqi\n"
        "2. 💳 Kaffaltii CBE Birr raawwadhu\n"
        "3. 📸 Screenshot nuuf ergi\n\n"
        "Nu qunnamaa: @oromowisdomofficial"
    )


@bot.message_handler(content_types=['photo', 'document'])
def handle_receipt(message):
    user = message.from_user

    # አድሚን PDF ልኮ ከጽሑፉ ላይ "fileid" ካለ የ PDF መለያ ቁጥሩን ይመልሳል
    if message.content_type == 'document' and message.caption and "fileid" in message.caption.lower():
        bot.reply_to(message, message.document.file_id)
        return

    key = user_selected_book.get(user.id, "1")
    book = BOOKS.get(key, list(BOOKS.values())[0])

    caption = (
        f"📝 *Ragaa Kaffaltii Haaraa*\n\n"
        f"📘 Kitaaba: {book['title']}\n"
        f"👤 Maqaa: {user.first_name}\n"
        f"🔗 Username: @{user.username if user.username else 'Hin qabu'}\n"
        f"🆔 User ID: {user.id}"
    )

    bot.reply_to(
        message,
        "✅ Ragaan kaffaltii keessan nuuf galeera!\n"
        "Yeroo gabaabaa keessatti mirkanaa'ee kitaaba PDF isiniif ergina.\n"
        "Galatoomaa! 🙏"
    )

    # የተመረጠውን መጽሐፍ PDF በራሱ መላክ
    pdf_id = book.get("file_id")
    if pdf_id:
        try:
            bot.send_document(
                message.chat.id,
                pdf_id,
                caption=f"📚 *{book['title']}*\nGalatoomaa! 🙏",
                parse_mode="Markdown"
            )
        except Exception as e:
            print(f"PDF send error: {e}")
    else:
        bot.send_message(message.chat.id, "⚠️ PDF ammatti qophaa'e hin jiru.")

    # ለአድሚን መፈለግ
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
