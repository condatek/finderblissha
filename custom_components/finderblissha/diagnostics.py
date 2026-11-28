"""Diagnostics for Finder Bliss config entries."""

from __future__ import annotations

from datetime import timedelta
from numbers import Real
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import DOMAIN
from .pyfinderbliss.device_parser import (
    matching_schedule_name,
    schedule_set_point_value,
)


def _is_normalizable_schedule(days: Any) -> bool:
    if not isinstance(days, list):
        return False

    for day in days:
        if not isinstance(day, dict):
            return False
        day_number = day.get("day")
        if isinstance(day_number, bool) or not isinstance(day_number, Real):
            return False

        set_points = day.get("setPoints", [])
        if not isinstance(set_points, list):
            return False
        for set_point in set_points:
            if not isinstance(set_point, dict):
                return False
            for key in ("hour", "minute"):
                value = set_point.get(key)
                if isinstance(value, bool) or not isinstance(value, Real):
                    return False
            value = schedule_set_point_value(set_point.get("setPoint"))
            if value is not None and (
                isinstance(value, bool) or not isinstance(value, Real)
            ):
                return False

    return True


def _schedule_shape(days: Any) -> dict[str, Any]:
    summary: dict[str, Any] = {
        "container_type": type(days).__name__,
        "day_count": len(days) if isinstance(days, (list, dict)) else None,
        "day_entry_keys": [],
        "set_point_entry_keys": [],
        "set_point_types": [],
        "normalized_set_point_value_types": [],
    }

    if not isinstance(days, list):
        return summary

    day_entries = [day for day in days if isinstance(day, dict)]
    summary["day_entry_keys"] = sorted({
        key for day in day_entries for key in day
    })
    set_points = []
    for day in day_entries:
        day_set_points = day.get("setPoints", [])
        if isinstance(day_set_points, list):
            set_points.extend(
                point for point in day_set_points if isinstance(point, dict)
            )
    summary["set_point_entry_keys"] = sorted({
        key for point in set_points for key in point
    })
    summary["set_point_types"] = sorted({
        type(point.get("setPoint")).__name__ for point in set_points
    })
    summary["normalized_set_point_value_types"] = sorted({
        type(schedule_set_point_value(point.get("setPoint"))).__name__
        for point in set_points
    })
    return summary


def _device_diagnostics(device: Any) -> dict[str, Any]:
    automatic_schedule = getattr(device, "automatic_schedule", None)
    active_days = (
        automatic_schedule.get("days")
        if isinstance(automatic_schedule, dict)
        else None
    )
    schedules = getattr(device, "schedules_parsed", [])
    schedules = schedules if isinstance(schedules, list) else []
    active_is_normalizable = _is_normalizable_schedule(active_days)

    presets = []
    for schedule in schedules:
        if not isinstance(schedule, dict):
            continue
        preset_days = schedule.get("days")
        preset_is_normalizable = _is_normalizable_schedule(preset_days)
        matches_active = None
        if active_is_normalizable and preset_is_normalizable:
            matches_active = matching_schedule_name(
                active_days, [schedule]
            ) is not None
        presets.append({
            "has_name": bool(schedule.get("name")),
            "matches_active": matches_active,
            "days": _schedule_shape(preset_days),
        })

    return {
        "model": getattr(device, "model", None),
        "tag": getattr(device, "tag", None),
        "online": getattr(device, "online", None),
        "mode": getattr(device, "mode", None),
        "mode_setting": getattr(device, "mode_setting", None),
        "automatic_schedule": _schedule_shape(active_days),
        "preset_count": len(schedules),
        "presets": presets,
    }


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: ConfigEntry
) -> dict[str, Any]:
    """Return sanitized coordinator and schedule-matching diagnostics."""
    entry_data = hass.data[DOMAIN][entry.entry_id]
    coordinator = entry_data["coordinator"]
    update_interval = getattr(coordinator, "update_interval", None)
    return {
        "coordinator": {
            "last_update_success": getattr(coordinator, "last_update_success", None),
            "last_exception_type": (
                type(coordinator.last_exception).__name__
                if getattr(coordinator, "last_exception", None) is not None
                else None
            ),
            "update_interval_seconds": (
                update_interval.total_seconds()
                if isinstance(update_interval, timedelta)
                else None
            ),
            "device_count": len(coordinator.data or []),
        },
        "devices": [
            _device_diagnostics(device) for device in (coordinator.data or [])
        ],
    }
