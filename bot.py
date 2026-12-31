import os
import json
import threading
import telebot
from telebot import types
from http.server import BaseHTTPRequestHandler, HTTPServer

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = "661177666"
CBE_ACCOUNT = "1000433352468 (Henok Teshome)"

bot = telebot.TeleBot(TOKEN)

# 📚 የመጻሕፍት ዝርዝር
BOOKS = {
    "1": {
        "title": "Hojii Online fi Bilbilaan Galii Argachuu",
        "price": "150 Birr",
        "price_num": 150,
        "file_id": os.getenv("PDF_FILE_ID_1", "")
    },
    "2": {
        "title": "Kitaaba Lammaffaa (Maqaa Kitaabaa)",
        "price": "150 Birr",
        "price_num": 150,
        "file_id": os.getenv("PDF_FILE_ID_2", "")
    },
}

user_selected_book = {}
SALES_FILE = "sales.json"


def load_sales():
    if not os.path.exists(SALES_FILE):
        return []
    try:
        with open(SALES_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def save_sale(record):
    sales = load_sales()
    sales.append(record)
    try:
        with open(SALES_FILE, "w", encoding="utf-8") as f:
            json.dump(sales, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"Sales save error: {e}")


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
            f"📘 <b>{book['title']}</b>\n\n"
            f"💰 <b>Gatii:</b> {book['price']}\n\n"
            f"Bituuf:\n"
            f"1️⃣ Kaffaltii CBE Birr irratti raawwadhaa\n"
            f"2️⃣ Screenshot ragaa kaffaltii asitti nuuf ergaa\n"
            f"3️⃣ Erga mirkanaa'ee booda PDF isiniif ergina.\n\n"
            f"Lakkoofsa CBE Birr: <code>{CBE_ACCOUNT}</code>\n"
            f"Kitaaba lakkoofsa: <b>{key}</b>"
        )
        bot.send_message(call.message.chat.id, text, parse_mode="HTML")
        bot.answer_callback_query(call.id)


@bot.message_handler(func=lambda m: m.text == "💳 Kaffaltii fi Ragaa")
def payment_info(message):
    key = user_selected_book.get(message.from_user.id)
    if key and key in BOOKS:
        book = BOOKS[key]
        title_line = f"📘 Kitaaba filatame: <b>{book['title']}</b>\n"
        price_line = f"Gatii: <b>{book['price']}</b>\n\n"
    else:
        title_line = ""
        price_line = "Gatii: <b>150 Birr</b>\n\n"

    text = (
        "💳 <b>Ragaa Kaffaltii fi Lakkoofsa Herrega</b>\n\n"
        f"{title_line}"
        f"Lakkoofsa CBE Birr: <code>{CBE_ACCOUNT}</code>\n"
        f"{price_line}"
        "📸 Kaffaltii erga raawwattanii booda, screenshot ragaa kaffaltii asitti nuuf ergaa.\n"
        "Erga kaffaltiin mirkanaa'ee booda kitaaba PDF isiniif ergina.\n\n"
        "Galatoomaa! 🙏"
    )
    bot.reply_to(message, text, parse_mode="HTML")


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


# ----------------- ADMIN COMMANDS -----------------

@bot.message_handler(commands=['approve'])
def admin_approve(message):
    if str(message.from_user.id) != ADMIN_ID:
        return

    parts = message.text.split()
    if len(parts) < 3:
        bot.reply_to(message, "⚠️ Fakkii: /approve <USER_ID> <BOOK_KEY>\nFkn: /approve 123456789 1")
        return

    target_id = parts[1].strip()
    book_key = parts[2].strip()

    book = BOOKS.get(book_key)
    if not book:
        bot.reply_to(message, f"⚠️ Kitaabni lakkoofsa {book_key} hin argamne.")
        return

    pdf_id = book.get("file_id")
    if not pdf_id:
        bot.reply_to(message, f"⚠️ PDF_FILE_ID_{book_key} hin qophaa'in. Render Environment keessatti galchi.")
        return

    try:
        bot.send_document(
            int(target_id),
            pdf_id,
            caption=f"📚 <b>{book['title']}</b>\nKaffaltiin keessan mirkanaa'eera!\nGalatoomaa! 🙏",
            parse_mode="HTML"
        )
    except Exception as e:
        bot.reply_to(message, f"❌ PDF erguun hin danda'amne: {e}")
        return

    try:
        bot.send_message(
            int(target_id),
            f"✅ Kaffaltiin keessan mirkanaa'eera!\n📚 {book['title']} PDF isiniif ergameera.\nGalatoomaa! 🙏"
        )
    except Exception:
        pass

    save_sale({
        "user_id": target_id,
        "book_key": book_key,
        "title": book["title"],
        "amount": book.get("price_num", 150),
        "date": message.date
    })

    bot.reply_to(
        message,
        f"✅ Mirkanaa'e!\n👤 User ID: {target_id}\n📘 Kitaaba: {book['title']}\n💰 {book['price']} PDF ergameera."
    )


@bot.message_handler(commands=['sales', 'shiyaa'])
def admin_sales(message):
    if str(message.from_user.id) != ADMIN_ID:
        return

    sales = load_sales()
    total_count = len(sales)
    total_birr = sum(int(s.get("amount", 0)) for s in sales)

    lines = [
        "📊 <b>Gabaasa Shiyaa (Sales)</b>",
        f"🧾 Lakkoofsa gurgurtaa: <b>{total_count}</b>",
        f"💰 Waliigala galii: <b>{total_birr} Birr</b>\n",
    ]

    for s in sales[-10:]:
        lines.append(f"• {s.get('title')} — {s.get('amount')} Birr (User: {s.get('user_id')})")

    bot.reply_to(message, "\n".join(lines), parse_mode="HTML")


# ----------------- FILE ID & RECEIPT -----------------

@bot.message_handler(commands=['fileid'])
def get_file_id_cmd(message):
    if str(message.from_user.id) != ADMIN_ID:
        return
    if message.reply_to_message and message.reply_to_message.document:
        bot.reply_to(message, message.reply_to_message.document.file_id)
    else:
        bot.reply_to(message, "⚠️ PDF (document) message irratti reply gochaa /fileid ergaa.")


@bot.message_handler(content_types=['photo', 'document'])
def handle_receipt(message):
    user = message.from_user

    # አድሚን Document ሲልክ -> file_id ይመልሳል
    if message.content_type == 'document' and str(user.id) == ADMIN_ID:
        bot.reply_to(message, message.document.file_id)
        return

    # የደንበኛ ክፍያ ስክሪንሾት
    key = user_selected_book.get(user.id, "1")
    book = BOOKS.get(key, list(BOOKS.values())[0])

    caption = (
        f"📝 <b>Ragaa Kaffaltii Haaraa</b>\n\n"
        f"📘 Kitaaba: {book['title']} (Lakkoofsa: {key})\n"
        f"💰 Gatii: {book['price']}\n"
        f"👤 Maqaa: {user.first_name}\n"
        f"🔗 Username: @{user.username if user.username else 'Hin qabu'}\n"
        f"🆔 User ID: <code>{user.id}</code>\n\n"
        f"Mirkanaafamuuf: /approve {user.id} {key}"
    )

    bot.reply_to(
        message,
        "✅ Ragaan kaffaltii keessan nuuf galeera!\n"
        "Yeroo gabaabaa keessatti mirkanaa'ee kitaaba PDF isiniif ergina.\n"
        "Galatoomaa! 🙏"
    )

    try:
        bot.forward_message(int(ADMIN_ID), message.chat.id, message.message_id)
        bot.send_message(int(ADMIN_ID), caption, parse_mode="HTML")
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
