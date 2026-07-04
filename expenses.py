from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

import database as db
from access import is_allowed
from keyboards import main_menu, expense_categories_kb, cancel_kb
from states import ExpenseStates
from utils import today_str, current_year_month, parse_amount, format_money

router = Router()


@router.message(F.text == "💰 Xarajat qo'shish")
@router.message(Command("add_expense"))
async def start_add_expense(message: Message, state: FSMContext):
    if not is_allowed(message.from_user.id):
        return
    await state.set_state(ExpenseStates.entering_amount)
    await message.answer("Xarajat summasini kiriting (so'mda):", reply_markup=cancel_kb())


@router.message(ExpenseStates.entering_amount)
async def enter_expense_amount(message: Message, state: FSMContext):
    amount = parse_amount(message.text)
    if amount is None:
        await message.answer("❗ Summani to'g'ri kiriting, masalan: 25000")
        return
    await state.update_data(amount=amount)
    await state.set_state(ExpenseStates.choosing_category)
    await message.answer("Kategoriyani tanlang:", reply_markup=expense_categories_kb())


@router.callback_query(F.data.startswith("cat_"))
async def choose_category(callback: CallbackQuery, state: FSMContext):
    category = callback.data.replace("cat_", "")
    await state.update_data(category=category)
    await state.set_state(ExpenseStates.entering_note)
    await callback.message.delete()
    await callback.message.answer("Izoh qo'shmoqchimisiz? Yozing yoki \"-\" deb yuboring.", reply_markup=cancel_kb())
    await callback.answer()


@router.message(ExpenseStates.entering_note)
async def enter_expense_note(message: Message, state: FSMContext):
    note = None if message.text.strip() == "-" else message.text.strip()
    data = await state.get_data()

    user_id = db.get_or_create_user(message.from_user.id, message.from_user.full_name)
    db.add_expense(
        user_id=user_id,
        amount=data["amount"],
        category=data["category"],
        note=note,
        expense_date=today_str(),
    )
    await state.clear()
    await message.answer(
        f"✅ Xarajat qo'shildi!\n{data['category']}: {format_money(data['amount'])} so'm",
        reply_markup=main_menu(),
    )


@router.message(Command("expenses_month"))
async def expenses_month_report(message: Message):
    if not is_allowed(message.from_user.id):
        return
    user_id = db.get_or_create_user(message.from_user.id, message.from_user.full_name)
    ym = current_year_month()
    rows = db.expenses_by_category_for_month(user_id, ym)
    total = db.sum_expenses_for_month(user_id, ym)

    if not rows:
        await message.answer("Bu oyda hali xarajat kiritilmagan.")
        return

    lines = [f"📊 {ym} oyi xarajatlari (kategoriya bo'yicha):\n"]
    for r in rows:
        percent = (r["total"] / total * 100) if total else 0
        lines.append(f"• {r['category']} — {format_money(r['total'])} so'm ({percent:.0f}%)")
    lines.append(f"\n💰 Jami: {format_money(total)} so'm")
    await message.answer("\n".join(lines))


@router.message(Command("expenses_today"))
async def expenses_today_report(message: Message):
    if not is_allowed(message.from_user.id):
        return
    user_id = db.get_or_create_user(message.from_user.id, message.from_user.full_name)
    today = today_str()
    rows = db.get_expenses_for_period(user_id, today, today)

    if not rows:
        await message.answer("Bugun hali xarajat kiritilmagan.")
        return

    total = sum(r["amount"] for r in rows)
    lines = [f"📅 Bugungi xarajatlar:\n"]
    for r in rows:
        note = f" — {r['note']}" if r["note"] else ""
        lines.append(f"• {r['category']}: {format_money(r['amount'])} so'm{note}")
    lines.append(f"\nJami: {format_money(total)} so'm")
    await message.answer("\n".join(lines))
