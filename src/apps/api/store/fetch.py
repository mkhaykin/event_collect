import logging
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Any

from clickhouse_connect.driver.asyncclient import AsyncClient

type RowMapper[T] = Callable[[Sequence[str], Sequence[Sequence[Any]]], list[T]]


@dataclass(frozen=True, slots=True)
class CompiledQuery:
    stmt: str
    params: dict[str, Any]


def build_col_index(column_names: Sequence[str]) -> dict[str, int]:
    return {name: i for i, name in enumerate(column_names)}


async def fetch_all[T](
    client: AsyncClient,
    query: CompiledQuery,
    mapper: RowMapper[T],
    *,
    logger: logging.Logger,
) -> list[T]:
    try:
        result = await client.query(query.stmt, query.params)
    except Exception:
        logger.exception("Ошибка выполнения запроса в ClickHouse")
        raise

    try:
        return mapper(result.column_names, result.result_rows)
    except Exception:
        logger.exception("Ошибка сборки результата запроса в ClickHouse")
        raise
