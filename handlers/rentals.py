from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from database.catalog_repo import get_car_card
from database.user_repo import get_user
from database.rentals_repo import (
    create_rental,
    get_user_rentals,
    cancel_user_rental,
    can_user_rate_car,
    save_rating,
    get_user_profile,
)
from keyboards import cancel_kb, confirm_rent_kb, cancel_rental_kb, main_menu_kb

router = Router()


class RentState(StatesGroup):
    waiting_days = State()
    waiting_confirm = State()



@router.callback_query(F.data.startswith("rent:"))
async def rent_start_handler(cb: CallbackQuery, state: FSMContext, pool):
    user = await get_user(pool, cb.from_user.id)
    if not user:
        await cb.answer("Please register first: /start.", show_alert=True)
        return

    car_id = int(cb.data.split(":", 1)[1])
    car = await get_car_card(pool, car_id)
    if not car:
        await cb.answer("This button does not work now.")
        return

    await state.set_state(RentState.waiting_days)
    await state.update_data(
        car_id=car["id"],
        car_title=car["title"],
        car_price=car["price"],
    )
    await cb.answer()
    await cb.message.answer("How many days?", reply_markup=cancel_kb())


@router.message(RentState.waiting_days)
async def rent_days_handler(msg: Message, state: FSMContext):
    if not msg.text:
        await msg.answer("Please write a number from 1 to 30.")
        return

    raw = msg.text.strip()
    if not raw.isdigit():
        await msg.answer("Please write a number from 1 to 30.")
        return

    days = int(raw)
    if not (1 <= days <= 30):
        await msg.answer("Please write a number from 1 to 30.")
        return

    data = await state.get_data()
    total = data["car_price"] * days

    await state.update_data(days=days)
    await state.set_state(RentState.waiting_confirm)

    await msg.answer(
        f"{data['car_title']}\nDays: {days}\nTotal: {total} somoni",
        reply_markup=confirm_rent_kb(),
    )


@router.callback_query(RentState.waiting_confirm, F.data == "confirm_rent")
async def rent_confirm_handler(cb: CallbackQuery, state: FSMContext, pool):
    data = await state.get_data()
    rental_id = await create_rental(
        pool,
        cb.from_user.id,
        data["car_id"],
        data["days"],
    )
    await state.clear()
    await cb.answer()
    await cb.message.answer(
        f"Your rental {rental_id} is saved.",
        reply_markup=main_menu_kb(),
    )


@router.callback_query(F.data == "menu:rentals")
async def my_rentals_handler(cb: CallbackQuery, pool):
    rentals = await get_user_rentals(pool, cb.from_user.id)
    await cb.answer()

    if not rentals:
        await cb.message.answer("You have no rentals.")
        return

    for r in rentals:
        text = (
            f"Rental {r['id']}: {r['car_title']}\n"
            f"Days: {r['days']}\n"
            f"Total: {r['total']} somoni\n"
            f"Status: {r['status']}"
        )
        kb = cancel_rental_kb(r["id"]) if r["status"] == "new" else None
        await cb.message.answer(text, reply_markup=kb)


@router.callback_query(F.data.startswith("cancel_rental:"))
async def cancel_rental_handler(cb: CallbackQuery, pool):
    rental_id = int(cb.data.split(":", 1)[1])
    updated_id = await cancel_user_rental(pool, rental_id, cb.from_user.id)

    if not updated_id:
        await cb.answer("This rental is not new.", show_alert=True)
        return

    await cb.answer()
    await cb.message.edit_text(f"Rental {rental_id} is canceled.")


@router.callback_query(F.data.startswith("rate:"))
async def rate_car_handler(cb: CallbackQuery, pool):
    parts = cb.data.split(":")
    if len(parts) != 3 or not parts[1].isdigit() or not parts[2].isdigit():
        await cb.answer("This button does not work now.")
        return

    car_id = int(parts[1])
    stars = int(parts[2])
    if not (1 <= stars <= 5):
        await cb.answer("This button does not work now.")
        return

    can_rate = await can_user_rate_car(pool, cb.from_user.id, car_id)
    if not can_rate:
        await cb.answer("You can't rate it: you have no rental.", show_alert=True)
        return

    await save_rating(pool, cb.from_user.id, car_id, stars)
    await cb.answer(f"Your rating: {stars}", show_alert=True)


@router.callback_query(F.data == "menu:profile")
async def profile_handler(cb: CallbackQuery, pool):
    profile = await get_user_profile(pool, cb.from_user.id)
    if not profile:
        await cb.answer("Please register first: /start.", show_alert=True)
        return

    await cb.answer()
    await cb.message.answer(
        f"Name: {profile['name']}\n"
        f"City: {profile['city']}\n"
        f"Rentals: {profile['rentals_count']}\n"
        f"Spent: {profile['total_spent']} somoni"
    )
