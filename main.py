import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

import config
import database as db
from scheduler import setup_scheduler

# Handlerlar - TARTIB MUHIM! "documents" eng oxirida bo'lishi kerak,
# chunki u ichida har qanday matnni "hujjat nomi" deb qidiruvchi umumiy handler bor.
from handlers import start, income, expenses, credits, counterparties, dashboard, documents

logging.basicConfig(level=logging.INFO)


async def main():
    db.init_db()

    bot = Bot(
        token=config.BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher(storage=MemoryStorage())

    dp.include_router(start.router)
    dp.include_router(income.router)
    dp.include_router(expenses.router)
    dp.include_router(credits.router)
    dp.include_router(counterparties.router)
    dp.include_router(dashboard.router)
    dp.include_router(documents.router)  # eng oxirida!

    setup_scheduler(bot)

    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
