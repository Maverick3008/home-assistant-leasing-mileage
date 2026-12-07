"""The Leasing Mileage integration."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady

from .const import DOMAIN, PLATFORMS


type LeasingMileageConfigEntry = ConfigEntry


async def async_setup_entry(
    hass: HomeAssistant, entry: LeasingMileageConfigEntry
) -> bool:
    """Set up Leasing Mileage from a config entry."""
    source = entry.options.get("odometer_entity", entry.data.get("odometer_entity"))
    if not source or hass.states.get(source) is None:
        raise ConfigEntryNotReady(f"Waiting for source entity {source}")

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(async_reload_entry))
    return True


async def async_unload_entry(
    hass: HomeAssistant, entry: LeasingMileageConfigEntry
) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_reload_entry(
    hass: HomeAssistant, entry: LeasingMileageConfigEntry
) -> None:
    """Reload Leasing Mileage when options are updated."""
    await hass.config_entries.async_reload(entry.entry_id)
