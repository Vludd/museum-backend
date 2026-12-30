import asyncio
import json
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class ResolumeAPIError(Exception):
    pass


class ResolumeAPITimeout(Exception):
    pass


def _fetch_composition(host: str, port: int, timeout: int) -> dict[str, Any]:
    url = f"http://{host}:{port}/api/v1/composition"

    request = Request(
        url,
        headers={"Accept": "application/json"},
        method="GET",
    )

    try:
        with urlopen(request, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))

    except HTTPError as exc:
        raise ResolumeAPIError(
            f"Resolume API returned HTTP {exc.code}"
        ) from exc

    except URLError as exc:
        if isinstance(exc.reason, TimeoutError):
            raise ResolumeAPITimeout(
                "Resolume API request timed out"
            ) from exc

        raise ResolumeAPIError(
            f"Cannot connect to Resolume API: {exc.reason}"
        ) from exc

    except TimeoutError as exc:
        raise ResolumeAPITimeout(
            "Resolume API request timed out"
        ) from exc

    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise ResolumeAPIError(
            "Invalid JSON response from Resolume API"
        ) from exc


async def get_volume(
    host: str,
    port: int = 8080,
    timeout: int = 5,
) -> dict[str, Any]:
    try:
        composition = await asyncio.to_thread(
            _fetch_composition,
            host,
            port,
            timeout,
        )

        volume = composition["audio"]["volume"]

        return {
            "value": float(volume["value"]),
            "min": float(volume["min"]),
            "max": float(volume["max"]),
            "unit": "dB",
            "source": "resolume_api",
        }

    except (KeyError, TypeError, ValueError) as exc:
        raise ResolumeAPIError(
            "Resolume API response does not contain valid volume data"
        ) from exc