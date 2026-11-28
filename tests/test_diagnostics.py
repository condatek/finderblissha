"""Tests for sanitized Finder Bliss diagnostics."""

import json
from datetime import timedelta
from types import SimpleNamespace

import pytest

from custom_components.finderblissha.const import DOMAIN
from custom_components.finderblissha.diagnostics import (
    async_get_config_entry_diagnostics,
)
from custom_components.finderblissha.pyfinderbliss.device_parser import parse_device_data
from custom_components.finderblissha.pyfinderbliss.pyfinderbliss_wrapper import BlissDevice

from .conftest import APP_DAYS, APP_DAYS_BLISS2, bliss2_device


@pytest.mark.asyncio
async def test_diagnostics_report_schedule_shapes_and_matches_without_identifiers():
    raw = bliss2_device(mode="AUTO", days=APP_DAYS_BLISS2)
    raw["schedules"] = json.dumps([{"name": "Home", "days": APP_DAYS}])
    device = BlissDevice(parse_device_data({"devices": [raw]})[0])
    coordinator = SimpleNamespace(
        data=[device],
        last_update_success=True,
        last_exception=None,
        update_interval=timedelta(seconds=60),
    )
    hass = SimpleNamespace(data={DOMAIN: {"entry-id": {"coordinator": coordinator}}})
    entry = SimpleNamespace(
        entry_id="entry-id",
        data={"username": "private-user", "password": "private-password"},
    )

    diagnostics = await async_get_config_entry_diagnostics(hass, entry)

    assert diagnostics["coordinator"] == {
        "last_update_success": True,
        "last_exception_type": None,
        "update_interval_seconds": 60,
        "device_count": 1,
    }
    device_diagnostics = diagnostics["devices"][0]
    assert device_diagnostics["tag"] == "BLISS2"
    assert device_diagnostics["automatic_schedule"]["day_count"] == 7
    assert device_diagnostics["automatic_schedule"]["set_point_types"] == ["dict"]
    assert device_diagnostics["presets"] == [{
        "has_name": True,
        "matches_active": True,
        "days": {
            "container_type": "list",
            "day_count": 7,
            "day_entry_keys": ["day", "setPoints"],
            "set_point_entry_keys": ["hour", "minute", "setPoint"],
            "set_point_types": ["int"],
            "normalized_set_point_value_types": ["int"],
        },
    }]
    assert device.serial_number not in repr(diagnostics)
    assert device.name not in repr(diagnostics)
    assert "private-user" not in repr(diagnostics)
    assert "private-password" not in repr(diagnostics)


@pytest.mark.asyncio
async def test_diagnostics_report_unrecognized_schedule_shape_without_failing():
    raw = bliss2_device(mode="AUTO")
    raw["settings"] = json.dumps({
        **json.loads(raw["settings"]),
        "automaticSchedule": {"days": {"monday": []}},
    })
    raw["schedules"] = json.dumps([{"name": "Home", "days": "unexpected"}])
    device = BlissDevice(parse_device_data({"devices": [raw]})[0])
    coordinator = SimpleNamespace(
        data=[device],
        last_update_success=False,
        last_exception=ValueError("private diagnostic detail"),
        update_interval=None,
    )
    hass = SimpleNamespace(data={DOMAIN: {"entry-id": {"coordinator": coordinator}}})
    entry = SimpleNamespace(entry_id="entry-id")

    diagnostics = await async_get_config_entry_diagnostics(hass, entry)

    assert diagnostics["coordinator"]["last_exception_type"] == "ValueError"
    assert "private diagnostic detail" not in repr(diagnostics)
    assert diagnostics["devices"][0]["automatic_schedule"]["container_type"] == "dict"
    assert diagnostics["devices"][0]["presets"][0]["matches_active"] is None
