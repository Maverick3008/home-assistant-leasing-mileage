"""Regression tests for the all-or-nothing excess mileage allowance."""
from datetime import datetime
from types import SimpleNamespace
from unittest.mock import Mock, patch

import pytest

from custom_components.leasing_mileage import config_flow as f, sensor
from custom_components.leasing_mileage.const import ATTR_FREE_ALLOWANCE, ATTR_FEE_FREE_LIMIT, ATTR_CHARGEABLE_EXCESS


def make_entity(reading, included=30_000, allowance=2_500, start=0, options=None):
    data = {
        f.CONF_VEHICLE_NAME: "Car",
        f.CONF_LEASE_START: "2026-01-01",
        f.CONF_LEASE_END: "2027-01-01",
        f.CONF_ODOMETER_ENTITY: "sensor.car",
        f.CONF_START_ODOMETER: start,
        f.CONF_INCLUDED_KM: included,
        f.CONF_EXCESS_COST: 0.10,
    }
    if allowance is not None:
        data[f.CONF_FREE_ALLOWANCE] = allowance
    entry = SimpleNamespace(entry_id="stable", data=data, options=options or {})
    hass = Mock()
    hass.states.get.return_value.state = str(reading)
    return sensor.LeasingMileageSensor(hass, entry, sensor.SENSOR_DESCRIPTIONS[0])


@pytest.mark.parametrize(
    ("distance", "raw_excess", "charged", "fee"),
    [
        (29_999, 0, 0, 0),
        (30_000, 0, 0, 0),
        (30_001, 1, 0, 0),
        (32_499, 2499, 0, 0),
        (32_500, 2500, 0, 0),
        (32_500.01, 2500.01, 2500.01, 250.001),
        (32_501, 2501, 2501, 250.10),
        (33_000, 3000, 3000, 300),
    ],
)
def test_inclusive_boundary(distance, raw_excess, charged, fee):
    entity = make_entity(distance)
    with patch.object(sensor.dt_util, "now", return_value=datetime(2027, 1, 1)):
        m = entity._calculate_metrics()
        assert m.projected_excess_distance == pytest.approx(raw_excess)
        assert m.projected_chargeable_excess_distance == pytest.approx(charged)
        assert m.estimated_excess_fee == pytest.approx(fee)
        assert m.fee_free_distance_limit == 32_500
        assert m.remaining_lease_distance == pytest.approx(32_500 - distance)
        assert m.remaining_contract_distance == pytest.approx(30_000 - distance)
        attrs = entity.extra_state_attributes
        assert attrs[ATTR_FREE_ALLOWANCE] == 2500
        assert attrs[ATTR_FEE_FREE_LIMIT] == 32500
        assert attrs[ATTR_CHARGEABLE_EXCESS] == pytest.approx(charged)


def test_old_entry_zero_allowance_and_options_override():
    with patch.object(sensor.dt_util, "now", return_value=datetime(2027, 1, 1)):
        old = make_entity(33_000, included=32_500, allowance=None)
        metrics = old._calculate_metrics()
        assert metrics.free_allowance == 0
        assert metrics.estimated_excess_fee == 50
        assert metrics.remaining_lease_distance == -500
        edited = make_entity(33_000, included=32_500, allowance=None,
                             options={f.CONF_INCLUDED_KM: 30_000, f.CONF_FREE_ALLOWANCE: 2500})
        assert edited._calculate_metrics().estimated_excess_fee == 300
        zero = make_entity(30_001, allowance=0)
        assert zero._calculate_metrics().estimated_excess_fee == 0.1


def test_projection_and_nonzero_start_exact_boundary():
    # 10 of 365 days: 1000 km projected 36500 km, precisely 2500 above 34000.
    with patch.object(sensor.dt_util, "now", return_value=datetime(2026, 1, 11)):
        entity = make_entity(1010.1, included=34000, allowance=2500, start=10.1)
        m = entity._calculate_metrics()
        assert m.projected_driven_distance == 36500
        assert m.projected_excess_distance == 2500
        assert m.estimated_excess_fee == 0
        higher = make_entity(1010.2, included=34000, allowance=2500, start=10.1)
        assert higher._calculate_metrics().estimated_excess_fee > 250
    with patch.object(sensor.dt_util, "now", return_value=datetime(2025, 12, 31)):
        assert entity._calculate_metrics().estimated_excess_fee == 0


def test_miles_and_rest_per_day():
    with patch.object(sensor.dt_util, "now", return_value=datetime(2026, 1, 11)):
        entity = make_entity(1000, included=20000, allowance=1000,
                             options={f.CONF_DISTANCE_UNIT_SYSTEM: f.UNIT_SYSTEM_IMPERIAL})
        m = entity._calculate_metrics()
        assert m.distance_unit == "mi"
        assert m.remaining_distance_per_day == pytest.approx(20000 / 355)
        assert m.projected_chargeable_excess_distance == 16500
        assert m.estimated_excess_fee == 1650


def test_fee_sensor_native_value_and_stable_name():
    entity = make_entity(32501)
    desc = next(d for d in sensor.SENSOR_DESCRIPTIONS if d.key == "estimated_excess_fee")
    fee_sensor = sensor.LeasingMileageSensor(entity.hass, entity._entry, desc)
    with patch.object(sensor.dt_util, "now", return_value=datetime(2027, 1, 1)):
        assert fee_sensor.native_value == 250.10
        assert fee_sensor.native_unit_of_measurement == "€"
        assert fee_sensor.unique_id == "stable_estimated_excess_fee"
    entity.hass.states.get.return_value.state = "32500"
    with patch.object(sensor.dt_util, "now", return_value=datetime(2027, 1, 1)):
        assert fee_sensor.native_value == 0


def test_legacy_form_defaults_to_zero():
    schema = f._schema({f.CONF_INCLUDED_KM: 32500}, "de").schema
    defaults = {key.schema: key.default() for key in schema if key.schema in
                (f.CONF_INCLUDED_KM, f.CONF_FREE_ALLOWANCE)}
    assert defaults == {f.CONF_INCLUDED_KM: 32500, f.CONF_FREE_ALLOWANCE: 0}
