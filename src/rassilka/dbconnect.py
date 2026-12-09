import asyncio
import asyncpg


async def main() -> None:
    pool = await asyncpg.create_pool(
        host="localhost",
        port=5432,
        user="postgres",
        password="root",
        database="rassilka",
        min_size=1,
        max_size=5,
    )

    try:
        async with pool.acquire() as conn:
            version = await conn.fetchval("SELECT version();")
            print(f"Подключение успешно!\nВерсия сервера: {version}")

        async with pool.acquire() as conn:
            current_db = await conn.fetchval("SELECT current_database();")
            current_user = await conn.fetchval("SELECT current_user;")
            print(f"База: {current_db}, пользователь: {current_user}")
    finally:
        await pool.close()


if __name__ == "__main__":
    asyncio.run(main())