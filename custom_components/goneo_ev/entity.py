from homeassistant.helpers.update_coordinator import CoordinatorEntity
from .const import DOMAIN
class GoneoEntity(CoordinatorEntity):
    _attr_has_entity_name = True
    def __init__(self, coordinator, entry):
        super().__init__(coordinator)
        self._attr_device_info = {"identifiers": {(DOMAIN, str(coordinator.pile_id))}, "name": entry.title, "manufacturer": "Goneo", "model": "EV Charger"}
