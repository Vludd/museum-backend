from dataclasses import dataclass, field
from typing import Any
import asyncio
import time

@dataclass
class RuntimeState:
    devices_status: list[dict[str, Any]] = field(default_factory=list)
    map_status: int | bool = 0
    map_start: int | None = None
    map_secs: int | None = 0
    secs: int = 0
    current_device_id: int = 0
    clients: set[Any] = field(default_factory=set)
    lock: asyncio.Lock = field(default_factory=asyncio.Lock)

    async def broadcast(self, message: dict[str, Any]) -> None:
        import json
        stale = []
        async with self.lock:
            clients = list(self.clients)
        for client in clients:
            try:
                await client.send_text(json.dumps(message, ensure_ascii=False))
            except Exception:
                stale.append(client)
        if stale:
            async with self.lock:
                for client in stale:
                    self.clients.discard(client)

    def get_current_seconds(self) -> int | None:
        if self.map_start is None or self.map_start == -1:
            return None
        return int(time.time()) - self.map_start
