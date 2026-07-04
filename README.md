# Shaxsiy Moliya Boti

TZ asosida yozilgan Telegram bot: daromad/xarajat, kreditlar (avtomatik eslatma bilan),
debitor/kreditor va hujjatlar (pasport va h.k.) saqlash.

## 1. O'rnatish

```bash
# 1. Loyihani kompyuteringizga tushiring (fayllarni papkaga joylashtiring)
cd expense_bot

# 2. Virtual muhit yaratish (tavsiya etiladi)
python3 -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# 3. Kutubxonalarni o'rnatish
pip install -r requirements.txt
```

## 2. Bot tokenini olish

1. Telegram'da **@BotFather** ga yozing
2. `/newbot` buyrug'ini yuboring, bot uchun nom va username bering
3. Sizga beriladigan tokenni nusxalab oling

## 3. Sozlash

`config.py` faylini oching va tokeningizni kiriting:

```python
BOT_TOKEN = "sizning_tokeningiz_shu_yerga"
```

Yoki muhitga environment variable sifatida bering (xavfsizroq usul):

```bash
export BOT_TOKEN="sizning_tokeningiz"
```

**Muhim:** `ALLOWED_USER_ID = 0` bo'lsa, bot birinchi bo'lib `/start` bosgan odamni
avtomatik "egasi" deb belgilab oladi va boshqa hech kim botdan foydalana olmaydi.
Agar o'z Telegram ID'ingizni oldindan bilsangiz (masalan @userinfobot orqali),
uni to'g'ridan-to'g'ri `config.py` ichiga yozib qo'yishingiz mumkin — bu ancha xavfsizroq:

```python
ALLOWED_USER_ID = 123456789
```

## 4. Botni ishga tushirish

```bash
python main.py
```

Bot ishga tushgach, Telegram'da botingizga o'ting va `/start` bosing.

## 5. Loyiha tuzilishi

```
expense_bot/
├── main.py                # Ishga tushirish nuqtasi
├── config.py              # Sozlamalar (token, ID va h.k.)
├── database.py            # SQLite bilan ishlash (barcha jadvallar)
├── keyboards.py           # Tugmalar/menyular
├── states.py              # FSM (bosqichma-bosqich so'rov) holatlari
├── access.py              # Faqat egasiga ruxsat berish logikasi
├── utils.py                # Yordamchi funksiyalar (sana, summa formatlash)
├── scheduler.py           # Kredit to'lovlari uchun avtomatik eslatmalar
├── requirements.txt
└── handlers/
    ├── start.py            # /start, asosiy menyu
    ├── income.py           # Daromad qo'shish, hisobotlar
    ├── expenses.py         # Xarajat qo'shish, hisobotlar
    ├── credits.py          # Kreditlar, to'lov grafigi
    ├── counterparties.py   # Debitor/Kreditor
    ├── documents.py        # Hujjatlarni saqlash va qidirish
    └── dashboard.py        # Umumiy holat paneli
```

## 6. Asosiy buyruqlar

| Buyruq | Vazifasi |
|---|---|
| `/start` | Botni ishga tushirish |
| `/menu` | Asosiy menyuni qayta ko'rsatish |
| `/add_income` | Daromad qo'shish |
| `/add_expense` | Xarajat qo'shish |
| `/income_month` | Joriy oy daromadlari |
| `/expenses_month` | Joriy oy xarajatlari (kategoriya bo'yicha) |
| `/expenses_today` | Bugungi xarajatlar |
| `/dashboard` | Umumiy moliyaviy holat |

Kreditlar, Debitor/Kreditor va Hujjatlar bo'limlari asosiy menyudagi tugmalar orqali ochiladi.

## 7. Hujjatlarni saqlash qanday ishlaydi

1. Botga pasport (yoki boshqa hujjat) rasmini yuboring
2. Bot nom so'raydi — masalan "Pasport" deb yozing
3. Keyinchalik istalgan vaqtda botga shunchaki **"Pasport"** deb yozsangiz, bot faylni topib qaytarib beradi

## 8. Ma'lumotlar bazasi

Bot ishga tushganda avtomatik ravishda `bot.db` nomli SQLite fayl yaratiladi —
alohida server yoki o'rnatish talab qilinmaydi. Zaxira nusxa olish uchun
shunchaki shu faylni nusxalab qo'ysangiz kifoya.

## 9. Botni doimiy ishlatish (production)

Kompyuter/serverni o'chirib qo'yganda ham bot ishlashi uchun uni serverga
(masalan VPS) joylashtirib, `systemd`, `screen`, `tmux` yoki `pm2` kabi vositalar
bilan orqa fonda ishlab turishini ta'minlash tavsiya etiladi. Masalan:

```bash
# screen yordamida
screen -S expense_bot
python main.py
# Ctrl+A keyin D — sessiyadan chiqish (bot ishlashda davom etadi)
```

## 10. Kelajakda kengaytirish uchun eslatma

- Kredit/kreditor to'lovlarini "✅ To'landi" tugmasi orqali belgilash uchun
  hozircha faqat kredit to'lovlari uchun inline tugma qo'shilgan
  (`confirm_paid_kb`) — buni to'liq ishlatish uchun eslatma xabariga shu
  tugmani biriktirish kerak (scheduler.py ichida).
- Hozirda bot bitta foydalanuvchi (shaxsiy) uchun mo'ljallangan. Agar bir nechta
  odam (masalan oila a'zolari) foydalanadigan bo'lsa, `access.py` dagi
  cheklovni o'zgartirish kerak bo'ladi.
