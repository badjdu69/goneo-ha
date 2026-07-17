from homeassistant.components.switch import SwitchEntity
from .const import DOMAIN
from .entity import GoneoEntity
async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([GoneoChargeSwitch(hass.data[DOMAIN][entry.entry_id], entry)])
class GoneoChargeSwitch(GoneoEntity, SwitchEntity):
    _attr_name = "Charge"
    _attr_icon = "mdi:ev-station"
    def __init__(self, coordinator, entry):
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{coordinator.pile_id}_charge"
    @property
    def is_on(self):
        m = self.coordinator.data.get("measurements", {})
        return bool((m.get("charge_kw") or 0) or (m.get("a_i") or 0) or m.get("sta") == 3)
    async def async_turn_on(self, **kwargs):
        await self.coordinator.api.start_charge(self.coordinator.pile_id, self.coordinator.selected_current)
        await self.coordinator.async_request_refresh()
    async def async_turn_off(self, **kwargs):
        await self.coordinator.api.stop_charge(self.coordinator.pile_id)
        await self.coordinator.async_request_refresh()
