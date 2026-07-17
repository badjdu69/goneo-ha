from __future__ import annotations

import asyncio
import json
from typing import Any
from urllib import error, request


class GoneoApiError(Exception):
    """Base Goneo API error."""


class GoneoAuthError(GoneoApiError):
    """Authentication error."""


class GoneoNoDataError(GoneoApiError):
    """Goneo returned 'no data'."""


class GoneoApi:
    def __init__(self, base_url: str, token: str, language: str = "fr") -> None:
        self._base_url = base_url.rstrip("/")
        self._token = token
        self._language = language

    async def _post(self, endpoint: str, payload: dict[str, Any]) -> dict[str, Any]:
        return await asyncio.to_thread(self._post_sync, endpoint, payload)

    def _post_sync(self, endpoint: str, payload: dict[str, Any]) -> dict[str, Any]:
        url = f"{self._base_url}/{endpoint.lstrip('/')}"
        body = json.dumps(payload, separators=(",", ":")).encode("utf-8")
        req = request.Request(
            url,
            data=body,
            method="POST",
            headers={
                "Content-Type": "application/json",
                "lang": self._language,
                "token": self._token,
                "User-Agent": "HomeAssistant-Goneo/0.2",
            },
        )

        try:
            with request.urlopen(req, timeout=20) as response:
                raw = response.read()
                if response.headers.get("Content-Encoding") == "gzip":
                    import gzip
                    raw = gzip.decompress(raw)
                data = json.loads(raw.decode("utf-8"))
        except error.HTTPError as exc:
            if exc.code in (401, 403):
                raise GoneoAuthError(f"HTTP {exc.code}") from exc
            raise GoneoApiError(f"HTTP {exc.code}") from exc
        except (error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            raise GoneoApiError(str(exc)) from exc

        code = data.get("code")
        if code not in (0, "0", None):
            msg = str(data.get("msg", "Unknown Goneo API error"))
            msg_lower = msg.lower()
            if "token" in msg_lower or "auth" in msg_lower:
                raise GoneoAuthError(msg)
            if msg in ("没有数据", "暂无数据") or "no data" in msg_lower:
                raise GoneoNoDataError(msg)
            raise GoneoApiError(msg)
        return data

    async def get_measurements(self, pile_id: int) -> dict[str, Any]:
        response = await self._post("acpile/measure", {"pile_id": pile_id})
        return response.get("data") or {}

    async def get_chargers(self) -> list[dict[str, Any]]:
        response = await self._post("acpile/get_list", {"page": 1})
        data = response.get("data") or {}
        return data.get("list") or []

    async def start_charge(self, pile_id: int, charge_rate: int) -> dict[str, Any]:
        return await self._post(
            "charge/start",
            {"pile_id": pile_id, "charge_rate": charge_rate},
        )

    async def stop_charge(self, pile_id: int) -> dict[str, Any]:
        return await self._post("charge/stop", {"pile_id": pile_id})

    async def get_soc_state(self, pile_id: int) -> dict[str, Any]:
        response = await self._post("charge/soc_state", {"pile_id": pile_id})
        return response.get("data") or {}
