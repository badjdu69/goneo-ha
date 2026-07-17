from datetime import timedelta
import logging
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from .api import GoneoApiError
_LOGGER = logging.getLogger(__name__)

class GoneoCoordinator(DataUpdateCoordinator):
    def __init__(self, hass, api, pile_id: int, scan_interval: int):
        super().__init__(hass, _LOGGER, name="Goneo EV Charger", update_interval=timedelta(seconds=scan_interval))
        self.api = api
        self.pile_id = pile_id
        self.selected_current = 6

    async def _async_update_data(self):
        try:
            measurements = await self.api.get_measurements(self.pile_id)
            chargers = await self.api.get_chargers()
            charger = next((x for x in chargers if int(x.get("pile_id", -1)) == self.pile_id), {})
            soc = await self.api.get_soc_state(self.pile_id)
            if charger.get("charge_rate") is not None:
                self.selected_current = int(charger["charge_rate"])
            return {"measurements": measurements, "charger": charger, "soc": soc}
        except GoneoApiError as exc:
            raise UpdateFailed(str(exc)) from exc
