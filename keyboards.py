from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardBuilder


def main_menu() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.row(KeyboardButton(text="💵 Daromad qo'shish"), KeyboardButton(text="💰 Xarajat qo'shish"))
    builder.row(KeyboardButton(text="🏦 Kreditlar"), KeyboardButton(text="🤝 Debitor/Kreditor"))
    builder.row(KeyboardButton(text="📁 Hujjatlarim"), KeyboardButton(text="📊 Dashboard"))
    return builder.as_markup(resize_keyboard=True)


def cancel_kb() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.row(KeyboardButton(text="❌ Bekor qilish"))
    return builder.as_markup(resize_keyboard=True)


def income_type_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="💼 Ish haqi", callback_data="income_salary")
    builder.button(text="🏢 Firma xizmati", callback_data="income_firm")
    builder.adjust(2)
    return builder.as_markup()


def expense_categories_kb() -> InlineKeyboardMarkup:
    categories = ["Oziq-ovqat", "Transport", "Kommunal", "Kiyim", "Sog'liq",
                  "Ko'ngilochar", "Ta'lim", "Boshqa"]
    builder = InlineKeyboardBuilder()
    for c in categories:
        builder.button(text=c, callback_data=f"cat_{c}")
    builder.adjust(2)
    return builder.as_markup()


def credits_menu_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="➕ Yangi kredit", callback_data="credit_add")
    builder.button(text="📋 Faol kreditlar", callback_data="credit_list")
    builder.adjust(1)
    return builder.as_markup()


def counterparty_menu_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="➕ Debitor qo'shish", callback_data="cp_add_debtor")
    builder.button(text="➕ Kreditor qo'shish", callback_data="cp_add_creditor")
    builder.button(text="📋 Debitorlar", callback_data="cp_list_debtor")
    builder.button(text="📋 Kreditorlar", callback_data="cp_list_creditor")
    builder.adjust(2)
    return builder.as_markup()


def documents_menu_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="📋 Ro'yxat", callback_data="doc_list")
    builder.button(text="🔎 Qidirish", callback_data="doc_search")
    builder.adjust(2)
    return builder.as_markup()


def confirm_paid_kb(payment_id: int, kind: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="✅ To'landi", callback_data=f"pay_{kind}_{payment_id}")
    return builder.as_markup()
