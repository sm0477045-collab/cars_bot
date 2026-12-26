async def create_rental(pool, user_id, car_id, days):
    return await pool.fetchval(
        """
        INSERT INTO rentals (user_id, car_id, days, status)
        VALUES ($1, $2, $3, 'new')
        RETURNING id
        """,
        user_id,
        car_id,
        days,
    )


async def get_user_rentals(pool, user_id):
    return await pool.fetch(
        """
        SELECT
            r.id,
            c.title AS car_title,
            r.days,
            (r.days * c.price) AS total,
            r.status
        FROM rentals r
        JOIN cars c ON c.id = r.car_id
        WHERE r.user_id = $1
        ORDER BY r.id DESC
        """,
        user_id,
    )


async def cancel_user_rental(pool, rental_id, user_id):
    return await pool.fetchval(
        """
        UPDATE rentals
        SET status = 'canceled'
        WHERE id = $1 AND user_id = $2 AND status = 'new'
        RETURNING id
        """,
        rental_id,
        user_id,
    )


async def can_user_rate_car(pool, user_id, car_id) -> bool:
    return await pool.fetchval(
        """
        SELECT EXISTS (
            SELECT 1
            FROM rentals
            WHERE user_id = $1
              AND car_id = $2
              AND status IN ('new', 'done')
        )
        """,
        user_id,
        car_id,
    )


async def save_rating(pool, user_id, car_id, stars):
    await pool.execute(
        """
        INSERT INTO ratings (user_id, car_id, stars)
        VALUES ($1, $2, $3)
        ON CONFLICT (user_id, car_id)
        DO UPDATE SET stars = EXCLUDED.stars
        """,
        user_id,
        car_id,
        stars,
    )


async def get_user_profile(pool, user_id):
    return await pool.fetchrow(
        """
        SELECT
            u.name,
            u.city,
            COUNT(r.id) AS rentals_count,
            COALESCE(SUM(r.days * c.price), 0) AS total_spent
        FROM users u
        LEFT JOIN rentals r
            ON r.user_id = u.telegram_id AND r.status != 'canceled'
        LEFT JOIN cars c
            ON c.id = r.car_id
        WHERE u.telegram_id = $1
        GROUP BY u.telegram_id, u.name, u.city
        """,
        user_id,
    )
