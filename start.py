from aiogram import Router, F
from aiogram.filters import Command, CommandStart
from aiogram.types import Message
from aiogram.fsm.context import FSMContext

import database as db
from access import is_allowed
from keyboards import main_menu

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message):
    if not is_allowed(message.from_user.id):
        await message.answer("⛔ Kechirasiz, bu bot faqat egasiga xizmat qiladi.")
        return

    db.get_or_create_user(message.from_user.id, message.from_user.full_name)
    await message.answer(
        "👋 Assalomu alaykum!\n\n"
        "Bu bot orqali siz:\n"
        "💵 Daromadlaringizni\n"
        "💰 Xarajatlaringizni\n"
        "🏦 Kreditlaringizni (avtomatik eslatma bilan)\n"
        "🤝 Debitor/Kreditorlaringizni\n"
        "📁 Muhim hujjatlaringizni (pasport va h.k.)\n\n"
        "yozib borishingiz va nazorat qilishingiz mumkin.\n\n"
        "Quyidagi menyudan kerakli bo'limni tanlang 👇",
        reply_markup=main_menu(),
    )


@router.message(F.text == "❌ Bekor qilish")
async def cancel_any(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Bekor qilindi.", reply_markup=main_menu())


@router.message(Command("menu"))
async def cmd_menu(message: Message):
    if not is_allowed(message.from_user.id):
        return
    await message.answer("Asosiy menyu:", reply_markup=main_menu())
