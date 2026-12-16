import voluptuous as vol

from homeassistant import config_entries
from homeassistant.data_entry_flow import FlowResult

from .const import (
    CONF_SCHOOL,
    CONF_SITE_ID,
    DOMAIN,
    SCHOOL_SITE_IDS,
)


class MenuLogicConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Set up a MenuLogic school menu."""

    VERSION = 1

    async def async_step_user(self, user_input=None) -> FlowResult:
        if user_input is not None:
            school = user_input[CONF_SCHOOL]
            site_id = SCHOOL_SITE_IDS[school]

            # Use the school name because some entries share a SiteId.
            await self.async_set_unique_id(
                f"menulogic_{school.casefold()}"
            )
            self._abort_if_unique_id_configured()

            return self.async_create_entry(
                title=school,
                data={
                    CONF_SCHOOL: school,
                    CONF_SITE_ID: site_id,
                },
            )

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_SCHOOL): vol.In(
                        list(SCHOOL_SITE_IDS)
                    )
                }
            ),
        )
