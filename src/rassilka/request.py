import re
import asyncpg

_IDENT_RE = re.compile(r"^[a-zA-Z_][a-zA-Z0-9_]*$")


def _validate_ident(name: str) -> str:
    if not _IDENT_RE.match(name):
        raise ValueError(f"Некорректное имя таблицы: {name!r}")
    return name


class Request:
    def __init__(self, connector: asyncpg.Connection) -> None:
        self.connector = connector

    async def check_table(self, table_name: str) -> bool:
        query = """
        SELECT EXISTS (
            SELECT 1
            FROM information_schema.tables
            WHERE table_schema = 'public' AND table_name = $1
        );
        """
        result = await self.connector.fetchval(query, table_name)
        return bool(result)

    async def create_table(self, table_name: str) -> None:
        safe_name = _validate_ident(table_name)
        query = f"""
        CREATE TABLE IF NOT EXISTS {safe_name} (
            user_id BIGINT PRIMARY KEY,
            statuse TEXT,
            description TEXT
        );
        """
        await self.connector.execute(query)

    async def seed_test_user(
        self,
        table_name: str,
        user_id: int = 695280564,
        statuse: str = "waiting",
        description: str | None = "malukch test",
    ) -> None:
        safe_name = _validate_ident(table_name)
        query = f"""
        INSERT INTO {safe_name} (user_id, statuse, description)
        VALUES ($1, $2, $3)
        ON CONFLICT (user_id) DO NOTHING;
        """
        await self.connector.execute(query, user_id, statuse, description)

    async def delete_table(self, table_name: str) -> None:
        safe_name = _validate_ident(table_name)
        query = f"DROP TABLE IF EXISTS {safe_name};"
        await self.connector.execute(query)