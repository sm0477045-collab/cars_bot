import asyncio
from aiogram import Bot, Dispatcher

from config import BOT_TOKEN
from database.db import create_tables, get_conection
from handlers import catalog, rentals, reports, common


bot = Bot(BOT_TOKEN)
dp = Dispatcher()


async def main():
    pool = await get_conection()
    try:
        await create_tables(pool)
        dp["pool"] = pool
        dp.include_router(catalog.router)
        dp.include_router(rentals.router)
        dp.include_router(reports.router)
        dp.include_router(common.router)
        await dp.start_polling(bot)
    except Exception as e:
        print("Error from main:", e)
    finally:
        await pool.close()


asyncio.run(main())
