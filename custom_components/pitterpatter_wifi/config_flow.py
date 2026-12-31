"""Adding PitterPatter: Wi-Fi: one confirmation, as there is nothing to fill in."""
from homeassistant.config_entries import ConfigFlow

from .const import DOMAIN


class WifiConfigFlow(ConfigFlow, domain=DOMAIN):
    """The manifest's single_config_entry refuses a second one."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        """Ask, then make the entry."""
        if user_input is None:
            return self.async_show_form(step_id="user")
        return self.async_create_entry(title="PitterPatter: Wi-Fi", data={})

    async def async_step_import(self, _data=None):
        """PitterPatter starts this for an add-on that has an entry from before the rename: nothing to ask."""
        return self.async_create_entry(title="PitterPatter: Wi-Fi", data={})
