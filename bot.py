
import os
import telebot

TOKEN = os.getenv("BOT_TOKEN")

bot = telebot.TeleBot(TOKEN)

@bot.message_handler(commands=['start'])
def start(message):
    bot.reply_to(
        message,
        "Baga nagaan dhuftan! 📚\n"
        "Oromo Wisdom Book Store\n"
        "Kitaabota Afaan Oromoo argachuuf nu hordofaa."
    )

@bot.message_handler(commands=['help'])
def help(message):
    bot.reply_to(message, "Nu qunnamaa: @oromowisdomofficial")

bot.infinity_polling()ű
