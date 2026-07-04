from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message

import database as db
from access import is_allowed
from utils import current_year_month, format_money
import config

router = Router()


@router.message(F.text == "📊 Dashboard")
@router.message(Command("dashboard"))
async def dashboard(message: Message):
    if not is_allowed(message.from_user.id):
        return

    user_id = db.get_or_create_user(message.from_user.id, message.from_user.full_name)
    ym = current_year_month()

    income_total = db.sum_incomes_for_month(user_id, ym)
    expense_total = db.sum_expenses_for_month(user_id, ym)
    balance = income_total - expense_total

    credits = db.get_active_credits(user_id)
    total_credit_debt = sum(db.get_remaining_debt(c["id"]) for c in credits)

    debtor_total, creditor_total = db.total_debtor_creditor_balance(user_id)

    upcoming_credit = db.get_upcoming_credit_payments(user_id, days_ahead=7)

    docs = db.list_documents(user_id)

    lines = [
        f"📊 <b>Dashboard — {ym}</b>\n",
        f"💵 Oylik daromad: {format_money(income_total)} so'm",
        f"💰 Oylik xarajat: {format_money(expense_total)} so'm",
        f"⚖️ Balans: {format_money(balance)} so'm\n",
        f"🏦 Faol kreditlar bo'yicha qolgan qarz: {format_money(total_credit_debt)} so'm",
        f"📥 Jami debitorlik (sizga qarzdorlar): {format_money(debtor_total)} so'm",
        f"📤 Jami kreditorlik (sizning qarzingiz): {format_money(creditor_total)} so'm\n",
    ]

    if upcoming_credit:
        lines.append("⏰ Yaqin 7 kun ichida to'lovlar:")
        for p in upcoming_credit:
            lines.append(f"• {p['credit_name']}: {format_money(p['amount'])} so'm — {p['due_date']}")
        lines.append("")

    lines.append(f"📁 Saqlangan hujjatlar: {len(docs)} ta")

    await message.answer("\n".join(lines), parse_mode="HTML")
