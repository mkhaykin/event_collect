import datetime
from dataclasses import dataclass
from typing import AsyncGenerator

from clickhouse_connect.driver import AsyncClient

from apps.api.stmt.get_devices_query import get_devices_availability_query
from libs.store import get_client


@dataclass(slots=True)
class DevicesResult:
    prev_from: str
    prev_to: str
    prev_online: int
    prev_offline: int

    cur_from: str
    cur_to: str
    cur_online: int
    cur_offline: int


class ClickhouseBackend:
    # TODO добавить логгер
    def __init__(
        self,
        client: AsyncClient,
    ) -> None:
        self._client = client

    async def get_devices_availability(
        self,
        hours_delta: int = 1,
        global_date: datetime.datetime | None = None,
    ) -> DevicesResult | None:
        query = get_devices_availability_query(hours_delta, global_date)
        try:
            rows = await self._client.query(query.stmt, query.params)
        except Exception as e:
            # TODO логирование
            print(e)
            return None

        for row in rows.result_rows:
            return DevicesResult(
                prev_from=row[0],
                prev_to=row[1],
                cur_from=row[2],
                cur_to=row[3],
                cur_online=row[4],
                cur_offline=row[5],
                prev_online=row[6],
                prev_offline=row[7],
            )
        return None

    @staticmethod
    async def factory(
        clickhouse_dsn: str = "",  # noqa: ARG004
    ) -> AsyncGenerator["ClickhouseBackend", None]:
        client = await get_client()
        try:
            yield ClickhouseBackend(client)
        finally:
            await client.close()
