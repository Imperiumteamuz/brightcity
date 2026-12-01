# 🌆 BrightCity — Mening Obod Shahrim

**BrightCity (Mening Obod Shahrim)** — fuqarolar va shahar mas'ul idoralari (avtomobil yo‘llari boshqarmasi, obodonlashtirish va kommunal xizmatlar) o‘rtasida tezkor, shaffof hamkorlikni yo‘lga qo‘yuvchi **Civic Tech** web-platformasi.

## 🎯 Muammo va Yechim

### Muammo

Shahar ko‘chalarida yuzaga keladigan asfalt chuqurlari, nosoz svetoforlar, yonmayotgan tungi chiroqlar va ochiq lyuklar haqida mas'ul idoralar har doim ham o‘z vaqtida xabar topavermaydi. Fuqarolarning an'anaviy murojaatlari esa ko‘pincha aniq joylashuvsiz, rasmsiz va natijasiz qolib ketadi.

### Yechim

**BrightCity** orqali har bir fuqaro muammoni telefonda rasmga olib, **aniq GPS koordinata** bilan bir necha soniyada xaritaga joylaydi. Boshqa fuqarolar muammoni tasdiqlab (ovoz berib) uning ustuvorligini oshiradi. Mas'ul davlat idorasi esa yopiq panel orqali muammolarni ustuvorlik tartibida ko‘rib, bartaraf etadi va **"Oldin / Keyin" (Before / After)** hisobotini e'lon qiladi.

## ✨ Asosiy imkoniyatlar

* **🤖 Telegram Bot orqali 1 klikda kirish (`@brightcityuzbot`):** SMS-kodlarsiz, to‘g‘ridan-to‘g‘ri Telegram botda kontaktni ulashish orqali ro‘yxatdan o‘tish va avtomatik bildirishnomalarga ulanish.

* **📍 Yuqori aniqlikdagi GPS (High-Accuracy Geolocation):** Murojaat yuborishda foydalanuvchining real koordinatasi avtomatik aniqlanadi va ko‘cha nomi topiladi.

* **🗺️ Interaktiv Shahar Xaritasi:** Bitta tugma orqali to‘liq ekranli xarita (ko‘chalar, sun'iy yo‘ldosh va ArcGIS qatlamlari) ochiladi. Muammolar holatiga qarab ranglar bilan ajralib turadi:

  * 🔴 **Yangi** — ko‘rib chiqilmoqda

  * 🟡 **Jarayonda** — brigada yuborilgan

  * 🟢 **Hal qilindi** — ta'mirlangan ("Oldin / Keyin" rasmi bilan)

* **👍 Jamoatchilik nazorati va ustuvorlik (Upvoting):** Eng ko‘p fuqaro tasdiqlagan muammolar mas'ullar panelida birinchi o‘ringa chiqadi.

* **🔒 Mas'ul Idoralar uchun Yopiq Panel:** Faqat xodim ID va PIN-kod orqali kiriladigan dispetcherlik markazi va KPI statistikasi.

* **📱 Mobil qurilmalarga to‘liq moslashgan:** Telefonlarda ilova darajasidagi qulay interfeys.

## 📂 Loyiha tuzilmasi

```
brightcity/
├── index.html      # Web ilova (Frontend, Interaktiv xarita, Mas'ullar paneli)
├── bot.py          # Telegram Bot (@brightcityuzbot) — Magic Link autentifikatsiya
└── README.md       # Loyiha hujjati

```

## 🛠 Texnologiyalar

| Qism | Texnologiyalar | 
| ----- | ----- | 
| **Frontend** | HTML5, Tailwind CSS, Vanilla JavaScript, Lucide Icons | 
| **Xarita & GPS** | Leaflet.js, HTML5 Geolocation API, OpenStreetMap Nominatim | 
| **Telegram Bot** | Python 3, `pyTelegramBotAPI` (TeleBot) | 
| **Hosting** | GitHub Pages | 

## 🚀 O‘rnatish va ishga tushirish

### 1. Repozitoriyni klonlash

```
git clone https://github.com/Imperiumteamuz/brightcity.git
cd brightcity

```

### 2. Web ilovani ishga tushirish

`index.html` faylini brauzerda oching yoki **GitHub Pages** orqali jonli havolaga chiqaring:

> 🔗 **Live Demo:** `https://Imperiumteamuz.github.io/brightcity/`

### 3. Telegram Botni (`@brightcityuzbot`) ishga tushirish

Kerakli kutubxonani o‘rnating:

```
pip install pyTelegramBotAPI

```

`bot.py` faylida quyidagi o‘zgaruvchilarni sozlang:

```
BOT_TOKEN = ""
SITE_URL = "https://Imperiumteamuz.github.io/brightcity/"

```

Botni ishga tushiring:

```
python bot.py

```

> ⚠️ **Xavfsizlik:** `BOT_TOKEN` qiymatini hech qachon ochiq repozitoriyga yuklamang.

## 🔐 Hakamlar uchun Demo Kirish (Mas'ullar Paneli)

Yopiq **Mas'ullar Paneli**ni sinab ko‘rish uchun saytning yuqori qismidagi **🔒 Mas'ullar** tugmasini bosing va quyidagi demo ma'lumotlarni kiriting:

* **Xodim ID:** `OBOD-01`

* **PIN-kod:** `2026`

## 🗺️ Kelajakdagi rivojlanish rejasi (Roadmap)

* \[ \] **Sun'iy Intellekt (AI) filtratsiyasi:** Yuklangan rasmlarda haqiqatan ham yo‘l yoki shahar muammosi borligini avtomatik tekshirish.

* \[ \] **Backend & Database:** PostgreSQL + PostGIS asosida kengaytiriladigan server qismi.

* \[ \] **Hududiy kengayish:** Urganch shahridan boshlab butun Xorazm viloyati va O‘zbekiston bo‘ylab joriy etish.

## 🤝 Hamkorlik

Loyiha shahar infratuzilmasini yaxshilash va ochiq fuqarolik jamiyatini rivojlantirish maqsadida yaratilgan. Taklif va hamkorlik uchun GitHub Issues orqali bog‘lanishingiz mumkin.
