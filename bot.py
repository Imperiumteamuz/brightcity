"""
BrightCity — Mening Obod Shahrim (@brightcityuzbot)
Telegram orqali ro'yxatdan o'tish va saytga avtomatik ulash (Magic Link) boti.

O'rnatish:
    pip install pyTelegramBotAPI

Ishga tushirish:
    python bot.py
"""

import urllib.parse
import telebot
from telebot import types

# ==========================================================
# 1. SOZLAMALAR (FAKAT KOMPYUTERINGIZDA TO'LDIRING)
# ==========================================================
# @BotFather bergan maxfiy tokenni kompyuteringizda shu yerga qo'ying
# (GitHub'ga yuklaganda bu joy bo'sh tursin!):
BOT_TOKEN = ""

# Sizning GitHub Pages sayt manzilingiz:
SITE_URL = "https://imperiumteamuz.github.io/brightcity/"

bot = telebot.TeleBot(BOT_TOKEN)

# Foydalanuvchilar ma'lumotini vaqtincha saqlash (chat_id -> dict)
user_sessions = {}


# ==========================================================
# 2. /start BUYRUQINI QABUL QILISH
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

        # Kontaktni ulashish tugmasini yaratish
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
# 3. KONTAKTNI QABUL QILISH VA ISM-FAMILIYA SO'RASH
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

        # Klaviaturani yopish va ism-familiya so'rash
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
# 4. ISM-FAMILIYANI QABUL QILISH VA SAYTGA KIRISH HAVOLASINI YUBORISH
# ==========================================================
@bot.message_handler(content_types=["text"])
def handle_text(message):
    try:
        chat_id = message.chat.id
        session = user_sessions.get(chat_id)

        # Agar foydalanuvchi ism-familiya bosqichida bo'lsa
        if session and session.get("step") == "waiting_name":
            full_name = message.text.strip()
            if len(full_name) < 3:
                bot.send_message(chat_id, "⚠️ Iltimos, to‘liq ism va familiyangizni kiriting:")
                return

            phone = session.get("phone", "")
            username = session.get("username", "")

            # Saytga avtomatik kirish (Magic Link) parametrlarini tuzish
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

            # Telegram faqat HTTPS havolalarni Inline tugma sifatida qabul qiladi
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
                # Agar localhost ishlatilsa, havolani matn sifatida yuborish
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
# 5. BOTNI ISHGA TUSHIRISH
# ==========================================================
if __name__ == "__main__":
    print("🚀 @brightcityuzbot ishga tushdi! To'xtatish uchun Ctrl+C bosing.")
    bot.infinity_polling(skip_pending=True)
