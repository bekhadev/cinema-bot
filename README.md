@"
# 🎬 Cinema Bot

Telegram orqali kinolarni qidirish, ko'rish va boshqarish uchun **Aiogram** asosida yozilgan asinxron Telegram bot.

## ✨ Imkoniyatlari
- 🔍 **Kino qidirish:** Kod yoki nom orqali kinolarni tezkor topish
- 📢 **Majburiy obuna:** Kanallarga obuna bo'lishni tekshirish va join-requestlarni qabul qilish
- 🛠 **Admin panel:** Yangi kino qo'shish, admin tayinlash va foydalanuvchilarga xabar (reklama) yuborish
- 🗄 **Ma'lumotlar bazasi:** Foydalanuvchilar va kinolar bazasini boshqarish

## 🛠 Texnologiyalar
- **Python 3.10+**
- **Aiogram** (Telegram Bot API)
- **SQLite / Database API**

## 🚀 Ishga tushirish

1. Repozitoriyni klonlang:
   \`\`\`bash
   git clone https://github.com/bekhadev/cinema-bot.git
   cd cinema-bot
   \`\`\`

2. Virtual muhit yarating va kutubxonalarni o'rnating:
   \`\`\`bash
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   \`\`\`

3. \`data/config.py\` fayliga bot tokeni va admin IDlarini kiriting, so'ng botni ishga tushiring:
   \`\`\`bash
   python app.py
   \`\`\`
"@ | Out-File -FilePath README.md -Encoding utf8
