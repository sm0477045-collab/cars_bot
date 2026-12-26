async def get_brands_with_counts(pool):
    return await pool.fetch(
        """
        SELECT b.id, b.title, COUNT(c.id) AS car_count
        FROM brands b
        LEFT JOIN cars c ON c.brand_id = b.id
        GROUP BY b.id, b.title
        ORDER BY b.title ASC
        """
    )


async def get_cars_by_brand(pool, brand_id: int):
    return await pool.fetch(
        """
        SELECT id, title, price
        FROM cars
        WHERE brand_id = $1
        ORDER BY title ASC
        """,
        brand_id,
    )

async def get_car_card(pool, car_id: int):
    return await pool.fetchrow(
        """
        SELECT
            c.id,
            c.title,
            c.price,
            b.title AS brand_title,
            AVG(r.stars) AS avg_rating,
            COUNT(r.stars) AS rating_count
        FROM cars c
        JOIN brands b ON b.id = c.brand_id
        LEFT JOIN ratings r ON r.car_id = c.id
        WHERE c.id = $1
        GROUP BY c.id, c.title, c.price, b.title
        """,
        car_id,
    )