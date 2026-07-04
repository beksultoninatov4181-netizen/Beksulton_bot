from apscheduler.schedulers.asyncio import AsyncIOScheduler
from aiogram import Bot

import database as db
import config
from utils import format_money


async def check_and_send_reminders(bot: Bot):
    """Har kuni ishga tushadi: muddati REMINDER_DAYS_BEFORE kun qolgan kredit
    to'lovlari bo'yicha foydalanuvchiga xabar yuboradi."""
    rows = db.get_all_pending_credit_reminders(config.REMINDER_DAYS_BEFORE)
    for r in rows:
        text = (
            f"⏰ Eslatma!\n\n"
            f"📌 Kredit: {r['credit_name']}\n"
            f"💰 To'lov summasi: {format_money(r['amount'])} so'm\n"
            f"📅 Muddati: {r['due_date']}\n\n"
            f"To'lovni unutmang!"
        )
        try:
            await bot.send_message(r["telegram_id"], text)
            db.mark_credit_reminder_sent(r["id"])
        except Exception as e:
            print(f"Eslatma yuborishda xatolik (user {r['telegram_id']}): {e}")


def setup_scheduler(bot: Bot) -> AsyncIOScheduler:
    scheduler = AsyncIOScheduler()
    scheduler.add_job(
        check_and_send_reminders,
        trigger="cron",
        hour=config.REMINDER_HOUR,
        minute=config.REMINDER_MINUTE,
        args=(bot,),
        id="credit_reminders",
        replace_existing=True,
    )
    scheduler.start()
    return scheduler
