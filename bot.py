"""
BrightCity — Mening Obod Shahrim (@brightcityuzbot)
24/7 Telegram Bot + Tezkor va Xavfsiz Gemini AI Proxy (Render.com)
"""

import json
import os
import secrets
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import telebot
from telebot import types

try:
    import requests
    _http_session = requests.Session()
except Exception:
    requests = None
    _http_session = None

# ==========================================================
# 1. SOZLAMALAR
# ==========================================================
BOT_TOKEN = os.environ.get("BOT_TOKEN", "").strip().strip('"').strip("'")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip().strip('"').strip("'")
GEMINI_MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-3.5-flash",
    "gemini-3.8-flash",
    "gemini-flash-latest",
]
GEMINI_MODEL = GEMINI_MODELS[0]
SITE_URL = "https://imperiumteamuz.github.io/brightcity/"

bot = telebot.TeleBot(BOT_TOKEN) if ":" in BOT_TOKEN else None

user_sessions = {}
auth_codes = {}
AUTH_CODE_TTL_SECONDS = 15 * 60


def generate_auth_code(full_name: str, username: str, phone: str) -> str:
    """APK ilova ichidan brauzerga chiqmasdan kirish uchun 6 xonali kod yaratadi."""
    now = time.time()
    expired = [k for k, v in auth_codes.items() if v.get("expires_at", 0) < now]
    for k in expired:
        auth_codes.pop(k, None)

    for _ in range(10):
        code = f"{secrets.randbelow(900000) + 100000}"
        if code not in auth_codes:
            auth_codes[code] = {
                "fullName": full_name,
                "username": f"@{username}" if username and not username.startswith("@") else (username or "@telegram_user"),
                "phone": phone,
                "expires_at": now + AUTH_CODE_TTL_SECONDS,
            }
            return code
    return "000000"


def _build_model_payload(raw_bytes: bytes, model_name: str, strip_thinking: bool = False) -> bytes:
    """Modelga mos eng tezkor JSON payload tayyorlaydi (thinkingConfig faqat qo'llab-quvvatlaydigan modellarga)."""
    try:
        obj = json.loads(raw_bytes.decode("utf-8"))
        gen_cfg = obj.setdefault("generationConfig", {})
        # 3.5 modellarida eskirgan temperature parametrini olib tashlaymiz
        if "3.5" in model_name:
            gen_cfg.pop("temperature", None)
            if not strip_thinking:
                gen_cfg.setdefault("thinkingConfig", {"thinkingLevel": "minimal"})
            else:
                gen_cfg.pop("thinkingConfig", None)
        else:
            gen_cfg.pop("thinkingConfig", None)
        return json.dumps(obj).encode("utf-8")
    except Exception:
        return raw_bytes


def _forward_gemini_request(url: str, body_bytes: bytes):
    """Doimiy Keep-Alive ulanish (requests.Session) orqali Google AI ga so'rov yuboradi."""
    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": GEMINI_API_KEY,
    }
    if _http_session is not None:
        resp = _http_session.post(url, data=body_bytes, headers=headers, timeout=10)
        return resp.status_code, resp.content

    req = urllib.request.Request(url, data=body_bytes, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status, resp.read()
    except urllib.error.HTTPError as http_err:
        return http_err.code, http_err.read()


# ==========================================================
# 2. BULUTLI SERVER (RENDER) VA TEZKOR AI PROXY
# ==========================================================
class HealthCheckHandler(BaseHTTPRequestHandler):
    def _send_cors_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def do_OPTIONS(self):
        self.send_response(204)
        self._send_cors_headers()
        self.end_headers()

    def do_GET(self):
        if self.path.rstrip("/") == "/api/health":
            payload = json.dumps({
                "ok": True,
                "aiConfigured": bool(GEMINI_API_KEY),
                "model": GEMINI_MODEL
            }).encode("utf-8")
            self.send_response(200)
            self._send_cors_headers()
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(payload)
            return

        self.send_response(200)
        self._send_cors_headers()
        self.send_header("Content-type", "text/plain; charset=utf-8")
        self.end_headers()
        status = "AI: YOQILGAN" if GEMINI_API_KEY else "AI: GEMINI_API_KEY kiritilmagan"
        self.wfile.write(f"BrightCity Bot + AI Server 24/7 ishlamoqda! ({status})".encode("utf-8"))

    def do_POST(self):
        route = self.path.rstrip("/")

        # APK ilova uchun 6 xonali Telegram kodni tekshirish
        if route == "/api/auth/verify-code":
            try:
                content_length = int(self.headers.get("Content-Length", 0))
                if content_length <= 0 or content_length > 4096:
                    raise ValueError("So'rov hajmi noto'g'ri")
                body = json.loads(self.rfile.read(content_length).decode("utf-8"))
                code = "".join(ch for ch in str(body.get("code", "")) if ch.isdigit())

                entry = auth_codes.get(code)
                if not entry or entry.get("expires_at", 0) < time.time():
                    auth_codes.pop(code, None)
                    payload = json.dumps({
                        "ok": False,
                        "error": "Kod noto‘g‘ri yoki muddati tugagan. Botda /start bosib yangi kod oling."
                    }).encode("utf-8")
                    self.send_response(400)
                    self._send_cors_headers()
                    self.send_header("Content-Type", "application/json; charset=utf-8")
                    self.end_headers()
                    self.wfile.write(payload)
                    return

                user_data = {
                    "fullName": entry["fullName"],
                    "username": entry["username"],
                    "phone": entry["phone"],
                }
                payload = json.dumps({"ok": True, "user": user_data}).encode("utf-8")
                self.send_response(200)
                self._send_cors_headers()
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(payload)
                return
            except Exception as exc:
                err = json.dumps({"ok": False, "error": str(exc)}).encode("utf-8")
                self.send_response(400)
                self._send_cors_headers()
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(err)
                return

        if route != "/api/gemini":
            self.send_response(404)
            self._send_cors_headers()
            self.end_headers()
            return

        if not GEMINI_API_KEY:
            err = json.dumps({
                "error": {"message": "Render serverda GEMINI_API_KEY Environment Variable kiritilmagan."}
            }).encode("utf-8")
            self.send_response(503)
            self._send_cors_headers()
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(err)
            return

        try:
            content_length = int(self.headers.get("Content-Length", 0))
            if content_length <= 0 or content_length > 12 * 1024 * 1024:
                raise ValueError("So'rov hajmi noto'g'ri")
            raw_body = self.rfile.read(content_length)

            last_http_err = None
            for model_name in GEMINI_MODELS:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent"
                payload_bytes = _build_model_payload(raw_body, model_name, strip_thinking=False)
                try:
                    status_code, resp_body = _forward_gemini_request(url, payload_bytes)
                    # Agar model thinkingConfig ni qabul qilmasa, usiz bir marta qayta urinamiz
                    if status_code == 400 and b"thinking" in resp_body.lower():
                        payload_bytes = _build_model_payload(raw_body, model_name, strip_thinking=True)
                        status_code, resp_body = _forward_gemini_request(url, payload_bytes)

                    if 200 <= status_code < 300:
                        self.send_response(status_code)
                        self._send_cors_headers()
                        self.send_header("Content-Type", "application/json; charset=utf-8")
                        self.end_headers()
                        self.wfile.write(resp_body)
                        return

                    last_http_err = (status_code, resp_body)
                    if status_code in (400, 404, 429, 500, 502, 503, 504):
                        continue
                    break
                except Exception as net_err:
                    last_http_err = (502, json.dumps({"error": {"message": str(net_err)}}).encode("utf-8"))
                    continue

            if last_http_err:
                self.send_response(last_http_err[0])
                self._send_cors_headers()
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(last_http_err[1])
                return
        except Exception as exc:
            err = json.dumps({"error": {"message": str(exc)}}).encode("utf-8")
            self.send_response(500)
            self._send_cors_headers()
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(err)

    def log_message(self, format, *args):
        pass


def start_health_server():
    port = int(os.environ.get("PORT", 8080))
    try:
        server = ThreadingHTTPServer(("0.0.0.0", port), HealthCheckHandler)
        print(f"🌐 Ko'p oqimli AI Server {port}-portda ishga tushdi.")
        server.serve_forever()
    except OSError:
        pass


# ==========================================================
# 3. /start BUYRUQINI QABUL QILISH
# ==========================================================
if bot:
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
    # 5. ISM-FAMILIYANI QABUL QILISH VA HAVOLA + 6 XONALI KOD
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
                apk_code = generate_auth_code(full_name, username, phone)

                summary_text = (
                    "🎉 <b>Tabriklaymiz! Ro‘yxatdan o‘tdingiz.</b>\n\n"
                    f"👤 <b>Ism-familiya:</b> {full_name}\n"
                    f"📱 <b>Telefon:</b> <code>{phone}</code>\n"
                    f"🆔 <b>Telegram:</b> @{username}\n\n"
                    f"🔑 <b>Android ilova (APK) uchun kirish kodi:</b> <code>{apk_code}</code>\n"
                    "<i>(Kod 15 daqiqa amal qiladi — nusxalab ilovaga kiriting)</i>\n\n"
                    "Yoki brauzerda kirish uchun pastdagi tugmani bosing:"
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
# 6. BOTNI VA AI SERVERNI ISHGA TUSHIRISH
# ==========================================================
if __name__ == "__main__":
    if bot:
        threading.Thread(target=start_health_server, daemon=True).start()
        print("🚀 @brightcityuzbot va Tezkor AI Proxy ishga tushdi!")
        bot.infinity_polling(skip_pending=True)
    else:
        print("⚠️ BOT_TOKEN noto'g'ri yoki kiritilmagan (ikki nuqta ':' yo'q). Faqat AI Proxy ishga tushirilmoqda...")
        start_health_server()
