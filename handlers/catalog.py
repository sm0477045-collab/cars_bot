from aiogram import Router, F
from aiogram.types import CallbackQuery

from database.catalog_repo import get_brands_with_counts, get_cars_by_brand, get_car_card
from keyboards import brands_kb, cars_kb, car_card_kb

router = Router()


@router.callback_query(F.data == "menu:catalog")
async def catalog_handler(cb: CallbackQuery, pool):
    brands = await get_brands_with_counts(pool)
    await cb.answer()

    if not brands:
        await cb.message.answer("No brands yet.")
        return

    await cb.message.answer("Choose a brand:", reply_markup=brands_kb(brands))


@router.callback_query(F.data.startswith("brand:"))
async def brand_cars_handler(cb: CallbackQuery, pool):
    brand_id = int(cb.data.split(":", 1)[1])
    cars = await get_cars_by_brand(pool, brand_id)

    if not cars:
        await cb.answer("Nothing here yet.", show_alert=True)
        return

    await cb.answer()
    await cb.message.answer("Choose a car:", reply_markup=cars_kb(cars))


@router.callback_query(F.data.startswith("car:"))
async def car_card_handler(cb: CallbackQuery, pool):
    car_id = int(cb.data.split(":", 1)[1])
    car = await get_car_card(pool, car_id)

    if not car:
        await cb.answer("This button does not work now.")
        return

    if car["rating_count"] == 0:
        rating_line = "Rating: no ratings yet."
    else:
        rating_line = f"Rating: {float(car['avg_rating']):.1f} ({car['rating_count']})"

    text = (
        f"{car['title']}\n"
        f"Brand: {car['brand_title']}\n"
        f"Price: {car['price']} somoni\n"
        f"{rating_line}"
    )

    await cb.answer()
    await cb.message.answer(text, reply_markup=car_card_kb(car["id"]))
