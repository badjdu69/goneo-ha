from homeassistant.components.sensor import SensorEntity
from .const import DOMAIN
from .entity import GoneoEntity
SENSORS = {
    "status": ("Code état", lambda d: d.get("measurements", {}).get("sta"), "mdi:information-outline", None),
    "voltage": ("Tension", lambda d: None if d.get("measurements", {}).get("ab_v") is None else d["measurements"]["ab_v"] / 10, "mdi:sine-wave", "V"),
    "current": ("Courant phase A", lambda d: None if d.get("measurements", {}).get("a_i") is None else d["measurements"]["a_i"] / 10, "mdi:current-ac", "A"),
    "wifi": ("Signal Wi-Fi", lambda d: d.get("measurements", {}).get("wifi_rssi"), "mdi:wifi", "%"),
    "charge_time": ("Temps de charge", lambda d: d.get("measurements", {}).get("charge_time"), "mdi:timer-outline", "s"),
    "charge_power_raw": ("Puissance de charge brute", lambda d: d.get("measurements", {}).get("charge_kw"), "mdi:flash", None),
    "session_energy_raw": ("Énergie session brute", lambda d: d.get("measurements", {}).get("charge_kwh"), "mdi:counter", None),
    "meter_energy_raw": ("Compteur énergie brut", lambda d: d.get("measurements", {}).get("meter_kwh"), "mdi:counter", None),
    "vehicle_soc": ("SOC initial véhicule", lambda d: d.get("soc", {}).get("initial_level"), "mdi:battery", "%"),
    "vehicle_capacity": ("Capacité batterie véhicule", lambda d: d.get("soc", {}).get("capacity"), "mdi:battery-high", "kWh"),
}
async def async_setup_entry(hass, entry, async_add_entities):
    c = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([GoneoSensor(c, entry, key, *cfg) for key, cfg in SENSORS.items()])
class GoneoSensor(GoneoEntity, SensorEntity):
    def __init__(self, coordinator, entry, key, name, fn, icon, unit):
        super().__init__(coordinator, entry)
        self._fn = fn
        self._key = key
        self._attr_name = name
        self._attr_icon = icon
        self._attr_native_unit_of_measurement = unit
        self._attr_unique_id = f"{coordinator.pile_id}_{key}"
    @property
    def native_value(self):
        return self._fn(self.coordinator.data)
    @property
    def extra_state_attributes(self):
        if self._key != "status":
            return None
        return {"measurements_raw": self.coordinator.data.get("measurements", {}), "charger_raw": self.coordinator.data.get("charger", {}), "soc_raw": self.coordinator.data.get("soc", {})}
