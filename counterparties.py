from datetime import date

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

import database as db
from access import is_allowed
from keyboards import main_menu, counterparty_menu_kb, cancel_kb
from states import CounterpartyStates
from utils import parse_amount, format_money, current_year_month

router = Router()


@router.message(F.text == "🤝 Debitor/Kreditor")
async def cp_menu(message: Message):
    if not is_allowed(message.from_user.id):
        return
    debtor_total, creditor_total = db.total_debtor_creditor_balance(
        db.get_or_create_user(message.from_user.id, message.from_user.full_name)
    )
    await message.answer(
        f"🤝 Debitor/Kreditor bo'limi\n\n"
        f"📥 Jami sizga qarzdorlik (debitor): {format_money(debtor_total)} so'm\n"
        f"📤 Jami sizning qarzingiz (kreditor): {format_money(creditor_total)} so'm",
        reply_markup=counterparty_menu_kb(),
    )


@router.callback_query(F.data.in_(["cp_add_debtor", "cp_add_creditor"]))
async def start_add_cp(callback: CallbackQuery, state: FSMContext):
    cp_type = "debtor" if callback.data == "cp_add_debtor" else "creditor"
    await state.update_data(type=cp_type)
    await state.set_state(CounterpartyStates.entering_name)
    await callback.message.delete()
    label = "Debitor (sizga qarzdor firma)" if cp_type == "debtor" else "Kreditor (siz qarzdor bo'lgan tomon)"
    await callback.message.answer(f"{label} nomini kiriting:", reply_markup=cancel_kb())
    await callback.answer()


@router.message(CounterpartyStates.entering_name)
async def cp_enter_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text.strip())
    await state.set_state(CounterpartyStates.entering_monthly_amount)
    await message.answer("Oylik (yoki kelishilgan) summani kiriting:")


@router.message(CounterpartyStates.entering_monthly_amount)
async def cp_enter_amount(message: Message, state: FSMContext):
    amount = parse_amount(message.text)
    if amount is None:
        await message.answer("❗ Summani to'g'ri kiriting.")
        return
    await state.update_data(monthly_amount=amount)
    await state.set_state(CounterpartyStates.entering_note)
    await message.answer("Izoh (shartnoma raqami va h.k.)? Yozing yoki \"-\":")


@router.message(CounterpartyStates.entering_note)
async def cp_enter_note(message: Message, state: FSMContext):
    note = None if message.text.strip() == "-" else message.text.strip()
    data = await state.get_data()

    user_id = db.get_or_create_user(message.from_user.id, message.from_user.full_name)
    cp_id = db.add_counterparty(
        user_id=user_id,
        name=data["name"],
        type_=data["type"],
        monthly_amount=data["monthly_amount"],
        note=note,
    )
    # joriy oy uchun birinchi kutilayotgan to'lovni yaratamiz
    ym = current_year_month()
    db.add_counterparty_payment(cp_id, ym, data["monthly_amount"], date.today().isoformat())

    await state.clear()
    label = "Debitor" if data["type"] == "debtor" else "Kreditor"
    await message.answer(
        f"✅ {label} qo'shildi!\n📌 {data['name']} — {format_money(data['monthly_amount'])} so'm/oy",
        reply_markup=main_menu(),
    )


@router.callback_query(F.data.in_(["cp_list_debtor", "cp_list_creditor"]))
async def list_cp(callback: CallbackQuery):
    cp_type = "debtor" if callback.data == "cp_list_debtor" else "creditor"
    user_id = db.get_or_create_user(callback.from_user.id, callback.from_user.full_name)
    rows = db.get_counterparties(user_id, cp_type)
    await callback.message.delete()

    label = "Debitorlar (sizga qarzdorlar)" if cp_type == "debtor" else "Kreditorlar (siz qarzdor bo'lganlar)"
    if not rows:
        await callback.message.answer(f"{label} ro'yxati bo'sh.", reply_markup=main_menu())
        await callback.answer()
        return

    lines = [f"📋 {label}:\n"]
    for r in rows:
        balance = db.get_counterparty_balance(r["id"])
        lines.append(f"• {r['name']} — qarz: {format_money(balance)} so'm (oyiga {format_money(r['monthly_amount'])})")
    await callback.message.answer("\n".join(lines), reply_markup=main_menu())
    await callback.answer()
