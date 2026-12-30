"""Source selection for the DM-MD8X1-4K-C console."""

import asyncio

from homeassistant.components.select import SelectEntity
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.restore_state import RestoreEntity

from .const import DOMAIN
from .matrix import async_send_console_command


# REPORTDM lists VGA on routes 1–4 and HDMI on routes 5–8.
ROUTES = {"HDMI 1": 5, "HDMI 2": 6, "HDMI 3": 7, "HDMI 4": 8, "Off": 11}


class Dm8x1InputSelect(SelectEntity, RestoreEntity):
    """Show the requested route through Home Assistant."""

    _attr_has_entity_name = True
    _attr_name = "Source"
    _attr_icon = "mdi:video-input-hdmi"
    _attr_should_poll = False
    _attr_options = list(ROUTES)

    def __init__(self, entry):
        self._host = entry.data["matrix_host"]
        self._port = entry.data["matrix_console_port"]
        self._lock = asyncio.Lock()
        self._attr_unique_id = f"{entry.entry_id}_source"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            manufacturer="Crestron",
            model="DM-MD8X1-4K-C",
            name="Crestron DM 8×1",
        )

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        previous = await self.async_get_last_state()
        if previous and previous.state in ROUTES:
            self._attr_current_option = previous.state

    async def async_select_option(self, option):
        async with self._lock:
            try:
                await async_send_console_command(
                    self._host, self._port, f"SETAVROUTE {ROUTES[option]}"
                )
            except (OSError, TimeoutError) as exc:
                raise HomeAssistantError(f"Could not set {option} on {self._host}: {exc}") from exc
            self._attr_current_option = option
            self.async_write_ha_state()
