from __future__ import annotations
import asyncio, gzip, json
from typing import Any
from urllib import error, request

class GoneoApiError(Exception):
    pass

class GoneoAuthError(GoneoApiError):
    pass

class GoneoApi:
    def __init__(self, base_url: str, token: str, language: str = "fr") -> None:
        self._base_url = base_url.rstrip("/")
        self._token = token
        self._language = language

    async def _post(self, endpoint: str, payload: dict[str, Any]) -> dict[str, Any]:
        return await asyncio.to_thread(self._post_sync, endpoint, payload)

    def _post_sync(self, endpoint: str, payload: dict[str, Any]) -> dict[str, Any]:
        url = f"{self._base_url}/{endpoint.lstrip('/')}"
        body = json.dumps(payload, separators=(",", ":")).encode()
        req = request.Request(url, data=body, method="POST", headers={
            "Content-Type": "application/json",
            "Accept-Encoding": "gzip",
            "lang": self._language,
            "token": self._token,
            "User-Agent": "HomeAssistant-Goneo/0.1",
        })
        try:
            with request.urlopen(req, timeout=20) as response:
                raw = response.read()
                if response.headers.get("Content-Encoding") == "gzip":
                    raw = gzip.decompress(raw)
                data = json.loads(raw.decode())
        except error.HTTPError as exc:
            if exc.code in (401, 403):
                raise GoneoAuthError(f"HTTP {exc.code}") from exc
            raise GoneoApiError(f"HTTP {exc.code}") from exc
        except Exception as exc:
            raise GoneoApiError(str(exc)) from exc
        code = data.get("code")
        if code not in (0, "0", None):
            msg = str(data.get("msg", "Goneo API error"))
            if "token" in msg.lower() or "auth" in msg.lower():
                raise GoneoAuthError(msg)
            raise GoneoApiError(msg)
        return data

    async def get_measurements(self, pile_id: int):
        return (await self._post("acpile/measure", {"pile_id": pile_id})).get("data", {})

    async def get_chargers(self):
        return (await self._post("acpile/get_list", {"page": 1})).get("data", {}).get("list", [])

    async def start_charge(self, pile_id: int, charge_rate: int):
        return await self._post("charge/start", {"pile_id": pile_id, "charge_rate": charge_rate})

    async def stop_charge(self, pile_id: int):
        return await self._post("charge/stop", {"pile_id": pile_id})

    async def get_soc_state(self, pile_id: int):
        return (await self._post("charge/soc_state", {"pile_id": pile_id})).get("data", {})
