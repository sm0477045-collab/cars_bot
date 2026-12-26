async def get_top_3_cars(pool):
    return await pool.fetch(
        """
        SELECT
            c.title,
            SUM(r.days) AS total_days
        FROM rentals r
        JOIN cars c ON c.id = r.car_id
        WHERE r.status != 'canceled'
        GROUP BY c.id, c.title
        ORDER BY total_days DESC, c.title ASC
        LIMIT 3
        """
    )


async def get_cars_without_rentals(pool):
    return await pool.fetch(
        """
        SELECT
            c.title,
            b.title AS brand_title
        FROM cars c
        JOIN brands b ON b.id = c.brand_id
        WHERE NOT EXISTS (
            SELECT 1
            FROM rentals r
            WHERE r.car_id = c.id
              AND r.status != 'canceled'
        )
        ORDER BY c.title ASC
        """
    )


async def get_expensive_cars(pool):
    return await pool.fetch(
        """
        SELECT
            c.title,
            c.price,
            b.title AS brand_title
        FROM cars c
        JOIN brands b ON b.id = c.brand_id
        WHERE c.price > (
            SELECT AVG(c2.price)
            FROM cars c2
            WHERE c2.brand_id = c.brand_id
        )
        ORDER BY c.price DESC, c.title ASC
        """
    )


async def get_best_clients(pool):
    return await pool.fetch(
        """
        WITH client_totals AS (
            SELECT
                u.telegram_id,
                u.name,
                SUM(r.days * c.price) AS total_spent
            FROM users u
            JOIN rentals r
                ON r.user_id = u.telegram_id AND r.status != 'canceled'
            JOIN cars c
                ON c.id = r.car_id
            GROUP BY u.telegram_id, u.name
        )
        SELECT name, total_spent
        FROM client_totals
        WHERE total_spent > (SELECT AVG(total_spent) FROM client_totals)
        ORDER BY total_spent DESC, name ASC
        """
    )
