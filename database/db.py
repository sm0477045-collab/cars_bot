import asyncpg 

from config import DATABASE_URL


async def get_conection():
    return await asyncpg.create_pool(DATABASE_URL, max_size=5, min_size=2)

async def create_tables(poll): 
    await poll.execute('''
    CREATE TABLE IF NOT EXISTS users (
        telegram_id BIGINT PRIMARY KEY,
        name VARCHAR(50) NOT NULL,
        city VARCHAR(50) NOT NULL
    );
    CREATE TABLE IF NOT EXISTS brands (
        id SERIAL PRIMARY KEY,
        title VARCHAR(50) NOT NULL UNIQUE
    );
    CREATE TABLE IF NOT EXISTS cars (
        id SERIAL PRIMARY KEY,
        brand_id INTEGER NOT NULL REFERENCES brands(id),
        title VARCHAR(50) NOT NULL,
        price INTEGER NOT NULL CHECK (price > 0)
    );
    CREATE TABLE IF NOT EXISTS rentals (
        id SERIAL PRIMARY KEY,
        user_id BIGINT NOT NULL REFERENCES users(telegram_id),
        car_id INTEGER NOT NULL REFERENCES cars(id),
        days INTEGER NOT NULL CHECK (days BETWEEN 1 AND 30),
        status VARCHAR(10) NOT NULL DEFAULT 'new'
            CHECK (status IN ('new', 'done', 'canceled'))
    );
    CREATE TABLE IF NOT EXISTS ratings (
        user_id BIGINT NOT NULL REFERENCES users(telegram_id),
        car_id INTEGER NOT NULL REFERENCES cars(id),
        stars INTEGER NOT NULL CHECK (stars BETWEEN 1 AND 5),
        PRIMARY KEY (user_id, car_id)
    );
        ''')