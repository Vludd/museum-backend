from typing import Any, cast
from mysql.connector import Error, aio
from app.config import settings

class DatabaseUnavailable(RuntimeError):
    pass

class Database:
    async def _connect(self):
        if not settings.mysql_enabled:
            raise DatabaseUnavailable("MySQL is not configured. Set MYSQL_USER and MYSQL_DATABASE in .env.")
        try:
            return await aio.connect(
                host=settings.mysql_host,
                port=settings.mysql_port,
                database=settings.mysql_database,
                user=settings.mysql_user,
                password=settings.mysql_password,
                connection_timeout=settings.mysql_connect_timeout,
                autocommit=False,
            )
        except Error as exc:
            raise DatabaseUnavailable(f"MySQL connection failed: {exc}") from exc

    async def fetch_all(self, query: str, params: tuple = ()) -> list[dict[str, Any]]:
        conn = await self._connect()
        try:
            cur = await conn.cursor(dictionary=True)
            await cur.execute(query, params)
            return cast(list[dict[str, Any]], await cur.fetchall())
        except Error as exc:
            raise DatabaseUnavailable(f"MySQL query failed: {exc}") from exc
        finally:
            await conn.close()

    async def execute_many(self, query: str, rows: list[tuple]) -> None:
        conn = await self._connect()
        try:
            cur = await conn.cursor()
            await cur.executemany(query, rows)
            await conn.commit()
        except Error as exc:
            await conn.rollback()
            raise DatabaseUnavailable(f"MySQL update failed: {exc}") from exc
        finally:
            await conn.close()

    async def load_devices_status(self) -> list[dict[str, Any]]:
        devices = await self.fetch_all("SELECT * FROM devices")
        queue = await self.fetch_all("SELECT * FROM queue")
        queue_by_id = {str(row.get("deviceId")): row for row in queue}
        result = []
        for device in devices:
            queued = queue_by_id.get(str(device.get("deviceId")), {})
            result.append({
                "deviceId": device.get("deviceId"),
                "deviceName": device.get("Name"),
                "duration": queued.get("duration", device.get("duration", 0)),
                "interval": queued.get("interval", 0),
                "usePir": device.get("canUsePir", 0),
                "volume": queued.get("volume", 0),
                "order": queued.get("orderNum", -1),
                "status": device.get("status", 0),
                "isPlay": 0,
                "command": 0,
                "progress": 0,
                "lastConnectTime": 0,
            })
        result.sort(key=lambda item: (item.get("order", -1) == -1, item.get("order", -1)))
        return result

db = Database()
