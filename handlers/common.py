from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from database.user_repo import get_user, create_user
from keyboards import CITIES, cancel_kb, cities_kb, main_menu_kb

router = Router()


class RegisterState(StatesGroup):
    waiting_name = State()
    waiting_city = State()


@router.message(CommandStart())
async def start_handler(msg: Message, state: FSMContext, pool):
    await state.clear()
    user = await get_user(pool, msg.from_user.id)

    if user:
        await msg.answer(
            f"Welcome back, {user['name']}!",
            reply_markup=main_menu_kb(),
        )
        return

    await state.set_state(RegisterState.waiting_name)
    await msg.answer(
        "Welcome to Drive Rent! What is your name?",
        reply_markup=cancel_kb(),
    )


@router.callback_query(F.data == "cancel")
async def cancel_handler(cb: CallbackQuery, state: FSMContext):
    current_state = await state.get_state()
    await state.clear()
    await cb.answer()

    if current_state in (RegisterState.waiting_name.state, RegisterState.waiting_city.state):
        await cb.message.answer("Canceled. Send /start to register.")
    else:
        await cb.message.answer("Canceled.", reply_markup=main_menu_kb())


@router.message(RegisterState.waiting_name, F.text)
async def name_handler(msg: Message, state: FSMContext):
    name = msg.text.strip()

    if len(name) > 50:
        await msg.answer("Too long. Maximum 50 letters.")
        return

    if not name:
        await msg.answer("Please answer the question above or press Cancel.")
        return

    await state.update_data(name=name)
    await state.set_state(RegisterState.waiting_city)
    await msg.answer("Choose your city:", reply_markup=cities_kb())


@router.callback_query(RegisterState.waiting_city, F.data.startswith("city:"))
async def city_handler(cb: CallbackQuery, state: FSMContext, pool):
    city = cb.data.split(":", 1)[1]
    if city not in CITIES:
        await cb.answer("This button does not work now.")
        return

    data = await state.get_data()
    name = data.get("name")

    await create_user(pool, cb.from_user.id, name, city)
    await state.clear()
    await cb.answer()

    await cb.message.answer(
        f"Nice to meet you, {name}!",
        reply_markup=main_menu_kb(),
    )


@router.message(StateFilter("*"), ~F.text.startswith("/"))
async def fallback_message(msg: Message, state: FSMContext):
    current_state = await state.get_state()
    if current_state is not None:
        await msg.answer("Please answer the question above or press Cancel.")
    else:
        await msg.answer("I do not understand. Send /start")


@router.callback_query()
async def fallback_callback(cb: CallbackQuery):
    await cb.answer("This button does not work now.")