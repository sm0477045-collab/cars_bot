from aiogram import Router, F
from aiogram.types import CallbackQuery

from database.reports_repo import (
    get_top_3_cars,
    get_cars_without_rentals,
    get_expensive_cars,
    get_best_clients,
)
from keyboards import reports_kb

router = Router()


@router.callback_query(F.data == "menu:reports")
async def reports_menu_handler(cb: CallbackQuery):
    await cb.answer()
    await cb.message.answer("Choose a report:", reply_markup=reports_kb())


@router.callback_query(F.data == "report:top3")
async def report_top3_handler(cb: CallbackQuery, pool):
    rows = await get_top_3_cars(pool)
    await cb.answer()

    if not rows:
        await cb.message.answer("No data yet.")
        return

    lines = [
        f"{idx}. {row['title']} - {row['total_days']} days"
        for idx, row in enumerate(rows, start=1)
    ]
    await cb.message.answer("Top 3:\n" + "\n".join(lines))


@router.callback_query(F.data == "report:no_rentals")
async def report_no_rentals_handler(cb: CallbackQuery, pool):
    rows = await get_cars_without_rentals(pool)
    await cb.answer()

    if not rows:
        await cb.message.answer("No data yet.")
        return

    lines = [f"{row['title']} ({row['brand_title']})" for row in rows]
    await cb.message.answer("No rentals:\n" + "\n".join(lines))


@router.callback_query(F.data == "report:expensive")
async def report_expensive_handler(cb: CallbackQuery, pool):
    rows = await get_expensive_cars(pool)
    await cb.answer()

    if not rows:
        await cb.message.answer("No data yet.")
        return

    lines = [
        f"{row['title']} - {row['price']} somoni ({row['brand_title']})"
        for row in rows
    ]
    await cb.message.answer("Expensive:\n" + "\n".join(lines))


@router.callback_query(F.data == "report:best_clients")
async def report_best_clients_handler(cb: CallbackQuery, pool):
    rows = await get_best_clients(pool)
    await cb.answer()

    if not rows:
        await cb.message.answer("No data yet.")
        return

    lines = [f"{row['name']} - {row['total_spent']} somoni" for row in rows]
    await cb.message.answer("Best clients:\n" + "\n".join(lines))
