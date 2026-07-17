from __future__ import annotations

import asyncio
from datetime import timedelta
import logging

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import GoneoApi, GoneoApiError, GoneoNoDataError

_LOGGER = logging.getLogger(__name__)


class GoneoCoordinator(DataUpdateCoordinator[dict]):
    def __init__(
        self,
        hass: HomeAssistant,
        api: GoneoApi,
        pile_id: int,
        scan_interval: int,
    ) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name="Goneo EV Charger",
            update_interval=timedelta(seconds=scan_interval),
        )
        self.api = api
        self.pile_id = pile_id
        self.selected_current = 6

    async def _get_measurements_tolerant(self) -> dict:
        """Retry once because Goneo may briefly answer 'no data' after start/stop."""
        try:
            return await self.api.get_measurements(self.pile_id)
        except GoneoNoDataError:
            await asyncio.sleep(2)
            try:
                return await self.api.get_measurements(self.pile_id)
            except GoneoNoDataError:
                previous = (self.data or {}).get("measurements", {})
                _LOGGER.debug("Goneo temporarily returned no measurement data")
                return previous

    async def _async_update_data(self) -> dict:
        previous = self.data or {}
        measurements = previous.get("measurements", {})
        charger = previous.get("charger", {})
        soc = previous.get("soc", {})

        try:
            measurements = await self._get_measurements_tolerant()
        except GoneoApiError as exc:
            # Keep previous values instead of making every entity unavailable
            # on a temporary cloud/API error.
            if not previous:
                raise UpdateFailed(str(exc)) from exc
            _LOGGER.warning("Goneo measurements update failed temporarily: %s", exc)

        try:
            chargers = await self.api.get_chargers()
            found = next(
                (item for item in chargers if int(item.get("pile_id", -1)) == self.pile_id),
                None,
            )
            if found is not None:
                charger = found
                if found.get("charge_rate") is not None:
                    self.selected_current = int(found["charge_rate"])
        except GoneoApiError as exc:
            _LOGGER.debug("Goneo charger list unavailable: %s", exc)

        try:
            soc = await self.api.get_soc_state(self.pile_id)
        except GoneoApiError as exc:
            _LOGGER.debug("Goneo SOC state unavailable: %s", exc)

        return {
            "measurements": measurements,
            "charger": charger,
            "soc": soc,
        }
