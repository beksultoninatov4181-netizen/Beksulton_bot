from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

import database as db
from access import is_allowed
from keyboards import main_menu, income_type_kb, cancel_kb
from states import IncomeStates
from utils import today_str, current_year_month, parse_amount, format_money

router = Router()


@router.message(F.text == "💵 Daromad qo'shish")
@router.message(Command("add_income"))
async def start_add_income(message: Message, state: FSMContext):
    if not is_allowed(message.from_user.id):
        return
    await state.set_state(IncomeStates.choosing_type)
    await message.answer("Daromad turini tanlang:", reply_markup=income_type_kb())


@router.callback_query(F.data.in_(["income_salary", "income_firm"]))
async def choose_income_type(callback: CallbackQuery, state: FSMContext):
    source_type = "salary" if callback.data == "income_salary" else "firm"
    await state.update_data(source_type=source_type)
    await callback.message.delete()

    if source_type == "firm":
        await state.set_state(IncomeStates.entering_firm_name)
        await callback.message.answer("Firma nomini kiriting:", reply_markup=cancel_kb())
    else:
        await state.update_data(firm_name=None)
        await state.set_state(IncomeStates.entering_amount)
        await callback.message.answer("Ish haqi summasini kiriting (so'mda):", reply_markup=cancel_kb())
    await callback.answer()


@router.message(IncomeStates.entering_firm_name)
async def enter_firm_name(message: Message, state: FSMContext):
    await state.update_data(firm_name=message.text.strip())
    await state.set_state(IncomeStates.entering_amount)
    await message.answer("Summani kiriting (so'mda):", reply_markup=cancel_kb())


@router.message(IncomeStates.entering_amount)
async def enter_income_amount(message: Message, state: FSMContext):
    amount = parse_amount(message.text)
    if amount is None:
        await message.answer("❗ Summani to'g'ri kiriting, masalan: 1500000")
        return
    await state.update_data(amount=amount)
    await state.set_state(IncomeStates.entering_note)
    await message.answer("Izoh qo'shmoqchimisiz? Yozing yoki \"-\" deb yuboring.", reply_markup=cancel_kb())


@router.message(IncomeStates.entering_note)
async def enter_income_note(message: Message, state: FSMContext):
    note = None if message.text.strip() == "-" else message.text.strip()
    data = await state.get_data()

    user_id = db.get_or_create_user(message.from_user.id, message.from_user.full_name)
    db.add_income(
        user_id=user_id,
        source_type=data["source_type"],
        firm_name=data.get("firm_name"),
        amount=data["amount"],
        income_date=today_str(),
        note=note,
    )
    await state.clear()

    label = "Ish haqi" if data["source_type"] == "salary" else f"Firma ({data.get('firm_name')})"
    await message.answer(
        f"✅ Daromad qo'shildi!\n{label}: {format_money(data['amount'])} so'm",
        reply_markup=main_menu(),
    )


@router.message(Command("income_month"))
async def income_month_report(message: Message):
    if not is_allowed(message.from_user.id):
        return
    user_id = db.get_or_create_user(message.from_user.id, message.from_user.full_name)
    ym = current_year_month()
    rows = db.get_incomes_for_month(user_id, ym)
    total = db.sum_incomes_for_month(user_id, ym)

    if not rows:
        await message.answer("Bu oyda hali daromad kiritilmagan.")
        return

    lines = [f"📊 {ym} oyi daromadlari:\n"]
    for r in rows:
        label = "Ish haqi" if r["source_type"] == "salary" else f"Firma: {r['firm_name']}"
        lines.append(f"• {label} — {format_money(r['amount'])} so'm ({r['income_date']})")
    lines.append(f"\n💵 Jami: {format_money(total)} so'm")
    await message.answer("\n".join(lines))
