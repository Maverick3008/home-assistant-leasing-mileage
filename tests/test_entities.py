"""Preserve registry identity and wait for the configured source."""
import asyncio
from types import SimpleNamespace
from unittest.mock import Mock, AsyncMock
import pytest
from homeassistant.exceptions import ConfigEntryNotReady
from custom_components.leasing_mileage import async_setup_entry, sensor


def test_source_and_entity_names():
    hass = Mock()
    hass.config_entries.async_forward_entry_setups = AsyncMock()
    entry = Mock(entry_id="stable", data={"vehicle_name": "Car"}, options={"odometer_entity": "sensor.source"})
    hass.states.get.return_value = None
    with pytest.raises(ConfigEntryNotReady):
        asyncio.run(async_setup_entry(hass, entry))
    hass.config_entries.async_forward_entry_setups.assert_not_awaited()
    hass.states.get.return_value = SimpleNamespace(attributes={})
    assert asyncio.run(async_setup_entry(hass, entry))
    hass.states.get.assert_called_with("sensor.source")
    for desc in sensor.SENSOR_DESCRIPTIONS:
        entity = sensor.LeasingMileageSensor(hass, entry, desc)
        entity.hass = hass
        assert entity.has_entity_name
        assert entity.name == desc.name
        assert entity.unique_id == f"stable_{desc.key}"
        assert entity.device_info["name"] == "Car"
