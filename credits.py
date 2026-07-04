from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

import database as db
from access import is_allowed
from keyboards import main_menu, credits_menu_kb, cancel_kb, confirm_paid_kb
from states import CreditStates
from utils import parse_amount, parse_date, format_money, today_str

router = Router()


@router.message(F.text == "🏦 Kreditlar")
async def credits_menu(message: Message):
    if not is_allowed(message.from_user.id):
        return
    await message.answer("Kreditlar bo'limi:", reply_markup=credits_menu_kb())


@router.callback_query(F.data == "credit_add")
async def start_add_credit(callback: CallbackQuery, state: FSMContext):
    await state.set_state(CreditStates.entering_name)
    await callback.message.delete()
    await callback.message.answer("Kredit nomini kiriting (masalan: \"Ipoteka - Hamkorbank\"):", reply_markup=cancel_kb())
    await callback.answer()


@router.message(CreditStates.entering_name)
async def credit_enter_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text.strip())
    await state.set_state(CreditStates.entering_total)
    await message.answer("Umumiy kredit summasini kiriting (so'mda):")


@router.message(CreditStates.entering_total)
async def credit_enter_total(message: Message, state: FSMContext):
    amount = parse_amount(message.text)
    if amount is None:
        await message.answer("❗ Summani to'g'ri kiriting.")
        return
    await state.update_data(total_amount=amount)
    await state.set_state(CreditStates.entering_monthly)
    await message.answer("Oylik to'lov summasini kiriting:")


@router.message(CreditStates.entering_monthly)
async def credit_enter_monthly(message: Message, state: FSMContext):
    amount = parse_amount(message.text)
    if amount is None:
        await message.answer("❗ Summani to'g'ri kiriting.")
        return
    await state.update_data(monthly_payment=amount)
    await state.set_state(CreditStates.entering_start_date)
    await message.answer("Birinchi to'lov sanasini kiriting (YYYY-MM-DD yoki DD.MM.YYYY):")


@router.message(CreditStates.entering_start_date)
async def credit_enter_start(message: Message, state: FSMContext):
    parsed = parse_date(message.text)
    if not parsed:
        await message.answer("❗ Sanani to'g'ri formatda kiriting, masalan: 2026-08-15")
        return
    await state.update_data(start_date=parsed)
    await state.set_state(CreditStates.entering_months)
    await message.answer("Necha oy davom etadi? (son kiriting, masalan: 12)")


@router.message(CreditStates.entering_months)
async def credit_enter_months(message: Message, state: FSMContext):
    try:
        months = int(message.text.strip())
        if months <= 0:
            raise ValueError
    except ValueError:
        await message.answer("❗ Butun son kiriting, masalan: 12")
        return

    data = await state.get_data()
    user_id = db.get_or_create_user(message.from_user.id, message.from_user.full_name)
    db.add_credit(
        user_id=user_id,
        name=data["name"],
        total_amount=data["total_amount"],
        monthly_payment=data["monthly_payment"],
        start_date=data["start_date"],
        months=months,
    )
    await state.clear()
    await message.answer(
        f"✅ Kredit qo'shildi!\n"
        f"📌 {data['name']}\n"
        f"Umumiy: {format_money(data['total_amount'])} so'm\n"
        f"Oylik: {format_money(data['monthly_payment'])} so'm x {months} oy\n\n"
        f"To'lov grafigi avtomatik yaratildi. Har bir to'lov muddatidan bir necha kun oldin "
        f"sizga eslatma yuboriladi.",
        reply_markup=main_menu(),
    )


@router.callback_query(F.data == "credit_list")
async def list_credits(callback: CallbackQuery):
    user_id = db.get_or_create_user(callback.from_user.id, callback.from_user.full_name)
    credits = db.get_active_credits(user_id)
    await callback.message.delete()

    if not credits:
        await callback.message.answer("Faol kreditlar yo'q.", reply_markup=main_menu())
        await callback.answer()
        return

    lines = ["🏦 Faol kreditlaringiz:\n"]
    for c in credits:
        remaining = db.get_remaining_debt(c["id"])
        lines.append(
            f"📌 {c['name']}\n"
            f"   Qolgan qarz: {format_money(remaining)} so'm\n"
            f"   Oylik to'lov: {format_money(c['monthly_payment'])} so'm\n"
        )
    await callback.message.answer("\n".join(lines), reply_markup=main_menu())
    await callback.answer()


@router.callback_query(F.data.startswith("pay_credit_"))
async def mark_paid(callback: CallbackQuery):
    payment_id = int(callback.data.replace("pay_credit_", ""))
    db.mark_credit_payment_paid(payment_id)
    await callback.message.edit_text(callback.message.text + "\n\n✅ To'landi deb belgilandi.")
    await callback.answer("To'lov belgilandi ✅")
