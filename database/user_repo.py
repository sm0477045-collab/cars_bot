async def get_user(pool, telegram_id: int):
    return await pool.fetchrow(
        "SELECT telegram_id, name, city FROM users WHERE telegram_id = $1",
        telegram_id,
    )


async def create_user(pool, telegram_id: int, name: str, city: str):
    await pool.execute(
        """
        INSERT INTO users (telegram_id, name, city)
        VALUES ($1, $2, $3)
        ON CONFLICT (telegram_id) DO NOTHING
        """,
        telegram_id,
        name,
        city,
    )