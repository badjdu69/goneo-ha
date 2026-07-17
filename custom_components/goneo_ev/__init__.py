from .api import GoneoApi
from .const import *
from .coordinator import GoneoCoordinator

async def async_setup_entry(hass, entry):
    api = GoneoApi(entry.data.get(CONF_BASE_URL, DEFAULT_BASE_URL), entry.data[CONF_TOKEN])
    coordinator = GoneoCoordinator(hass, api, int(entry.data[CONF_PILE_ID]), int(entry.options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)))
    await coordinator.async_config_entry_first_refresh()
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True

async def async_unload_entry(hass, entry):
    ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if ok:
        hass.data[DOMAIN].pop(entry.entry_id)
    return ok
