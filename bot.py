"""
BrightCity — Mening Obod Shahrim (@brightcityuzbot)
Telegram orqali ro'yxatdan o'tish va saytga avtomatik ulash (Magic Link) boti.
Bulutli serverda (Render.com) 24/7 ishlashga moslashtirilgan.
"""

import os
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
import telebot
from telebot import types

# ==========================================================
# 1. SOZLAMALAR
# ==========================================================
# Bulutli serverda (Render) token Environment Variables orqali olinadi.
# Kompyuterda tekshirmoqchi bo'lsangiz, bo'sh qo'shtirnoq ichiga yozishingiz mumkin
# (lekin GitHub'ga yuklaganda bo'sh qoldiring!).
BOT_TOKEN = os.environ.get("BOT_TOKEN", "")

# Sizning GitHub Pages sayt manzilingiz:
SITE_URL = "https://imperiumteamuz.github.io/brightcity/"

if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN topilmadi! Serverda Environment Variable sifatida BOT_TOKEN qo'shing.")

bot = telebot.TeleBot(BOT_TOKEN)

# Foydalanuvchilar ma'lumotini vaqtincha saqlash (chat_id -> dict)
user_sessions = {}


# ==========================================================
# 2. BULUTLI SERVER (RENDER) UCHUN KICHIK WEB-SERVER
# ==========================================================
class HealthCheckHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write("BrightCity Bot 24/7 ishlamoqda!".encode("utf-8"))

    def log_message(self, format, *args):
        # Keraksiz loglarni yashirish
        pass


def start_health_server():
    port = int(os.environ.get("PORT", 8080))
    try:
        server = HTTPServer(("0.0.0.0", port), HealthCheckHandler)
        print(f"🌐 Server {port}-portda ishga tushdi.")
        server.serve_forever()
    except OSError:
        # Lokal kompyuterda port band bo'lsa ham bot ishlashda davom etadi
        pass


# ==========================================================
# 3. /start BUYRUQINI QABUL QILISH
# ==========================================================
@bot.message_handler(commands=["start"])
def handle_start(message):
    try:
        chat_id = message.chat.id
        user_sessions[chat_id] = {
            "step": "waiting_contact",
            "phone": None,
            "username": message.from_user.username or f"id{chat_id}",
        }

        markup = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
        contact_btn = types.KeyboardButton(
            text="📱 Kontaktni ulashish (Share Contact)",
            request_contact=True,
        )
        markup.add(contact_btn)

        bot.send_message(
            chat_id,
            "👋 Assalomu alaykum!\n\n"
            "<b>BrightCity (Mening Obod Shahrim)</b> platformasiga xush kelibsiz.\n\n"
            "Ro‘yxatdan o‘tish uchun pastdagi <b>«📱 Kontaktni ulashish»</b> tugmasini bosing:",
            parse_mode="HTML",
            reply_markup=markup,
        )
    except Exception as e:
        print(f"[XATO - /start]: {e}")


# ==========================================================
# 4. KONTAKTNI QABUL QILISH VA ISM-FAMILIYA SO'RASH
# ==========================================================
@bot.message_handler(content_types=["contact"])
def handle_contact(message):
    try:
        chat_id = message.chat.id
        phone = message.contact.phone_number
        if not phone.startswith("+"):
            phone = "+" + phone

        username = message.from_user.username or f"id{chat_id}"

        user_sessions[chat_id] = {
            "step": "waiting_name",
            "phone": phone,
            "username": username,
        }

        bot.send_message(
            chat_id,
            f"✅ Telefon raqamingiz tasdiqlandi: <code>{phone}</code>\n\n"
            "Endi iltimos, <b>Ism va Familiyangizni</b> yozib yuboring\n"
            "<i>(Masalan: Shahriyor Saparbayev)</i>:",
            parse_mode="HTML",
            reply_markup=types.ReplyKeyboardRemove(),
        )
    except Exception as e:
        print(f"[XATO - contact]: {e}")


# ==========================================================
# 5. ISM-FAMILIYANI QABUL QILISH VA SAYTGA KIRISH HAVOLASINI YUBORISH
# ==========================================================
@bot.message_handler(content_types=["text"])
def handle_text(message):
    try:
        chat_id = message.chat.id
        session = user_sessions.get(chat_id)

        if session and session.get("step") == "waiting_name":
            full_name = message.text.strip()
            if len(full_name) < 3:
                bot.send_message(chat_id, "⚠️ Iltimos, to‘liq ism va familiyangizni kiriting:")
                return

            phone = session.get("phone", "")
            username = session.get("username", "")

            query_params = urllib.parse.urlencode(
                {
                    "tg_auth": "1",
                    "name": full_name,
                    "username": username,
                    "phone": phone,
                }
            )
            magic_link = f"{SITE_URL.rstrip('/')}?{query_params}"

            session["step"] = "done"

            summary_text = (
                "🎉 <b>Tabriklaymiz! Ro‘yxatdan o‘tdingiz.</b>\n\n"
                f"👤 <b>Ism-familiya:</b> {full_name}\n"
                f"📱 <b>Telefon:</b> <code>{phone}</code>\n"
                f"🆔 <b>Telegram:</b> @{username}\n\n"
                "Endi saytga kirish uchun pastdagi tugmani bosing:"
            )

            if magic_link.startswith("https://"):
                inline_kb = types.InlineKeyboardMarkup()
                login_btn = types.InlineKeyboardButton(
                    text="✅ BrightCity saytiga kirish",
                    url=magic_link,
                )
                inline_kb.add(login_btn)
                bot.send_message(
                    chat_id,
                    summary_text,
                    parse_mode="HTML",
                    reply_markup=inline_kb,
                )
            else:
                bot.send_message(
                    chat_id,
                    f"{summary_text}\n\n🔗 {magic_link}",
                    parse_mode="HTML",
                )
        else:
            bot.send_message(
                chat_id,
                "Ro‘yxatdan o‘tishni boshlash uchun /start buyrug‘ini bosing.",
            )
    except Exception as e:
        print(f"[XATO - text]: {e}")


# ==========================================================
# 6. BOTNI ISHGA TUSHIRISH
# ==========================================================
if __name__ == "__main__":
    threading.Thread(target=start_health_server, daemon=True).start()
    print("🚀 @brightcityuzbot ishga tushdi!")
    bot.infinity_polling(skip_pending=True)
