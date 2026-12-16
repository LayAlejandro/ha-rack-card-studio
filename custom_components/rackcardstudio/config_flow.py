"""Set up RackCardStudio without accounts, credentials or options."""
from homeassistant import config_entries
from . import DOMAIN


class RackCardStudioConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        if self.hass.config_entries.async_entries(DOMAIN):
            return self.async_abort(reason='already_configured')
        if user_input is not None:
            return self.async_create_entry(title='RackCardStudio', data={}, description='default')
        return self.async_show_form(step_id='user')

    async def async_on_create_entry(self, result):
        """Disable polling only for a newly created configuration entry."""
        self.hass.config_entries.async_update_entry(
            result['result'], pref_disable_polling=True,
        )
        return result
