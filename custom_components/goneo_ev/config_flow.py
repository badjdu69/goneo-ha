import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_NAME
from homeassistant.core import callback
from .api import GoneoApi, GoneoApiError, GoneoAuthError
from .const import *

class GoneoConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1
    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            api = GoneoApi(user_input[CONF_BASE_URL], user_input[CONF_TOKEN])
            try:
                chargers = await api.get_chargers()
            except GoneoAuthError:
                errors["base"] = "invalid_auth"
            except GoneoApiError:
                errors["base"] = "cannot_connect"
            else:
                pile_id = int(user_input[CONF_PILE_ID])
                charger = next((x for x in chargers if int(x.get("pile_id", -1)) == pile_id), None)
                if charger is None:
                    errors["base"] = "charger_not_found"
                else:
                    await self.async_set_unique_id(f"goneo_{pile_id}")
                    self._abort_if_unique_id_configured()
                    return self.async_create_entry(title=user_input.get(CONF_NAME) or charger.get("name") or f"Goneo {pile_id}", data={CONF_TOKEN:user_input[CONF_TOKEN], CONF_PILE_ID:pile_id, CONF_BASE_URL:user_input[CONF_BASE_URL]})
        return self.async_show_form(step_id="user", data_schema=vol.Schema({
            vol.Optional(CONF_NAME, default="Goneo EV Charger"): str,
            vol.Required(CONF_TOKEN): str,
            vol.Required(CONF_PILE_ID): int,
            vol.Optional(CONF_BASE_URL, default=DEFAULT_BASE_URL): str,
        }), errors=errors)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return GoneoOptionsFlow(config_entry)

class GoneoOptionsFlow(config_entries.OptionsFlow):
    def __init__(self, config_entry):
        self.config_entry = config_entry
    async def async_step_init(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)
        return self.async_show_form(step_id="init", data_schema=vol.Schema({vol.Optional(CONF_SCAN_INTERVAL, default=self.config_entry.options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)): vol.All(vol.Coerce(int), vol.Range(min=5, max=300))}))
