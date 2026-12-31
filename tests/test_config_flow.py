"""Validate leasing data, localized fields and odometer values."""
import asyncio
from unittest.mock import Mock, AsyncMock, PropertyMock, patch
from types import SimpleNamespace
from custom_components.leasing_mileage import config_flow as f
from custom_components.leasing_mileage.sensor import _as_float


def test_flows():
    asyncio.run(check_flows())


async def check_flows():
    assert f._language() == "en"
    assert f._normalize_user_input(None, "de") is None
    data = {f.CONF_VEHICLE_NAME: " Cupra ", f.CONF_LEASE_START: "2025-09-01",
            f.CONF_LEASE_END: "2027-09-01", f.CONF_ODOMETER_ENTITY: "sensor.odometer",
            f.CONF_DISTANCE_UNIT_SYSTEM: f.DEFAULT_DISTANCE_UNIT_SYSTEM,
            f.CONF_CURRENCY: f.DEFAULT_CURRENCY, f.CONF_START_ODOMETER: 10,
            f.CONF_INCLUDED_KM: 18000, f.CONF_FREE_ALLOWANCE: 2500, f.CONF_EXCESS_COST: 0.13}
    for language in ("en", "de"):
        visible = {f._form_key(key, language): value for key, value in data.items()}
        assert f._normalize_user_input(visible, language) == data
    assert f._validate_user_input({})["base"] == "invalid_date"
    assert f._validate_user_input({**data, f.CONF_FREE_ALLOWANCE: 0}) == {}
    for key, value in [(f.CONF_INCLUDED_KM, 0), (f.CONF_START_ODOMETER, -1),
                       (f.CONF_EXCESS_COST, "nan"), (f.CONF_FREE_ALLOWANCE, -1),
                       (f.CONF_FREE_ALLOWANCE, "nan"), (f.CONF_FREE_ALLOWANCE, "inf"),
                       (f.CONF_FREE_ALLOWANCE, "not a number"), (f.CONF_LEASE_END, "2025-09-01")]:
        assert key in f._validate_user_input({**data, key: value})
    assert _as_float("123,4") == 123.4
    for reading in ("inf", "nan", "unknown"):
        assert _as_float(reading) is None
    flow = f.LeasingMileageConfigFlow()
    flow.async_set_unique_id = AsyncMock()
    flow._abort_if_unique_id_configured = Mock()
    entry = SimpleNamespace(data=data, options={})
    opt = flow.async_get_options_flow(entry)
    with patch.object(type(opt), "config_entry", new_callable=PropertyMock, return_value=entry):
        for handler, step in ((flow, flow.async_step_user), (opt, opt.async_step_init)):
            handler.hass = Mock()
            handler.hass.config.language = "de-DE"
            handler.async_show_form = handler.async_create_entry = lambda **kw: kw
            schema = (await step())["data_schema"].schema
            free_field = next(key for key in schema if key.schema == f.CONF_FREE_ALLOWANCE)
            assert free_field.default() == (2500 if handler is opt else 0)
            assert (await step({}))["errors"]
            handler.hass.states.get.return_value = None
            assert "missing_source" in (await step(data))["errors"].values()
            handler.hass.states.get.return_value = object()
            result = (await step(data))["data"]
            assert result[f.CONF_VEHICLE_NAME] == "Cupra"
            assert result[f.CONF_FREE_ALLOWANCE] == 2500
    flow.async_set_unique_id.assert_awaited_once_with("cupra")


def test_lease_boundaries():
    from datetime import datetime
    from custom_components.leasing_mileage import sensor

    data = {f.CONF_VEHICLE_NAME: "Car", f.CONF_LEASE_START: "2026-01-01",
            f.CONF_LEASE_END: "2027-01-01", f.CONF_ODOMETER_ENTITY: "sensor.car",
            f.CONF_INCLUDED_KM: 10000, f.CONF_EXCESS_COST: 0.1}
    entry = SimpleNamespace(entry_id="test", data=data, options={})
    hass = Mock()
    hass.states.get.return_value.state = "12000"
    entity = sensor.LeasingMileageSensor(hass, entry, sensor.SENSOR_DESCRIPTIONS[0])
    for today, elapsed, remaining in [(datetime(2025, 12, 2), 0, 365),
                                      (datetime(2026, 1, 5), 4, 361),
                                      (datetime(2027, 2, 1), 365, 0)]:
        with patch.object(sensor.dt_util, "now", return_value=today):
            metrics = entity._calculate_metrics()
            assert (metrics.days_so_far, metrics.remaining_days) == (elapsed, remaining)
