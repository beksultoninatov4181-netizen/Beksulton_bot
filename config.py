import os

# Bot tokenini @BotFather dan oling va shu yerga qo'ying
# (yoki BOT_TOKEN nomli environment variable orqali bering)
BOT_TOKEN = os.getenv("BOT_TOKEN", "PUT_YOUR_BOT_TOKEN_HERE")

# Bot faqat shu Telegram ID ga xizmat qiladi (shaxsiy bot).
# O'z ID'ingizni bilish uchun @userinfobot ga /start yozing.
# 0 qoldirilsa - bot birinchi /start yozgan odamni avtomatik "egasi" deb belgilab oladi.
ALLOWED_USER_ID = int(os.getenv("ALLOWED_USER_ID", "0"))

DB_PATH = os.getenv("DB_PATH", "bot.db")

# To'lov muddatidan necha kun oldin eslatma yuborilsin
REMINDER_DAYS_BEFORE = int(os.getenv("REMINDER_DAYS_BEFORE", "3"))

# Har kuni soat nechada eslatmalar tekshirilsin (24 soatlik format)
REMINDER_HOUR = int(os.getenv("REMINDER_HOUR", "9"))
REMINDER_MINUTE = int(os.getenv("REMINDER_MINUTE", "0"))
