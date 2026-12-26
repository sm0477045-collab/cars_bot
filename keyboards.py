from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

CITIES = ["Dushanbe", "Khujand", "Bokhtar", "Kulob"]


def cancel_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Cancel", callback_data="cancel")]
        ]
    )


def cities_kb() -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(text=city, callback_data=f"city:{city}")]
        for city in CITIES
    ]
    rows.append([InlineKeyboardButton(text="Cancel", callback_data="cancel")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def main_menu_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="Catalog", callback_data="menu:catalog"),
                InlineKeyboardButton(text="My rentals", callback_data="menu:rentals"),
            ],
            [
                InlineKeyboardButton(text="Profile", callback_data="menu:profile"),
                InlineKeyboardButton(text="Reports", callback_data="menu:reports"),
            ],
        ]
    )


def brands_kb(brands) -> InlineKeyboardMarkup:
    rows = [
        [
            InlineKeyboardButton(
                text=f"{b['title']} ({b['car_count']})",
                callback_data=f"brand:{b['id']}",
            )
        ]
        for b in brands
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows)


def cars_kb(cars) -> InlineKeyboardMarkup:
    rows = [
        [
            InlineKeyboardButton(
                text=f"{c['title']} - {c['price']} somoni",
                callback_data=f"car:{c['id']}",
            )
        ]
        for c in cars
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows)


def car_card_kb(car_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Rent", callback_data=f"rent:{car_id}")],
            [
                InlineKeyboardButton(text=str(star), callback_data=f"rate:{car_id}:{star}")
                for star in range(1, 6)
            ],
        ]
    )


def confirm_rent_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Confirm", callback_data="confirm_rent")]
        ]
    )


def cancel_rental_kb(rental_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Cancel rental",
                    callback_data=f"cancel_rental:{rental_id}",
                )
            ]
        ]
    )


def reports_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Top 3", callback_data="report:top3")],
            [InlineKeyboardButton(text="No rentals", callback_data="report:no_rentals")],
            [InlineKeyboardButton(text="Expensive", callback_data="report:expensive")],
            [InlineKeyboardButton(text="Best clients", callback_data="report:best_clients")],
        ]
    )
