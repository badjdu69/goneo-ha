from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.helpers.restore_state import RestoreEntity
from .const import DOMAIN
from .entity import GoneoEntity
async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([GoneoCurrentNumber(hass.data[DOMAIN][entry.entry_id], entry)])
class GoneoCurrentNumber(GoneoEntity, RestoreEntity, NumberEntity):
    _attr_name = "Intensité sélectionnée"
    _attr_native_min_value = 6
    _attr_native_max_value = 32
    _attr_native_step = 1
    _attr_native_unit_of_measurement = "A"
    _attr_mode = NumberMode.SLIDER
    _attr_icon = "mdi:current-ac"
    def __init__(self, coordinator, entry):
        GoneoEntity.__init__(self, coordinator, entry)
        self._attr_unique_id = f"{coordinator.pile_id}_current"
    @property
    def native_value(self):
        return self.coordinator.selected_current
    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        old = await self.async_get_last_state()
        if old:
            try:
                value = int(float(old.state))
                if 6 <= value <= 32:
                    self.coordinator.selected_current = value
            except Exception:
                pass
    async def async_set_native_value(self, value):
        self.coordinator.selected_current = int(value)
        self.async_write_ha_state()
