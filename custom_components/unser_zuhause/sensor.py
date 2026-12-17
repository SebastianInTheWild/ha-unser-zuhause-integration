"""Zähler: Lichter an, offene Rollos, offene Fenster & Türen, Personen zu Hause."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.const import EVENT_CORE_CONFIG_UPDATE, SUN_EVENT_SUNRISE, SUN_EVENT_SUNSET, EntityCategory
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.event import async_track_time_change
from homeassistant.helpers.restore_state import RestoreEntity
from homeassistant.helpers.sun import get_astral_event_date
from homeassistant.util import dt as dt_util

from . import UzConfigEntry
from .const import (
    CONF_DIRECTION_LABELS,
    CONF_HOLIDAYS,
    CONF_SEASON,
    COVERS_OPEN,
    DOMAIN,
    LIGHTS_ON,
    OPENINGS_COUNT,
    OPENINGS_OPEN,
    PERSONS_HOME,
    REPORTS,
    SHUTTER_CONFIG,
    SHUTTER_TYPE,
)
from .entity import UzEntity
from .report import report_signal

# translation_key → Gruppe im Tracker
SENSORS = {
    LIGHTS_ON: LIGHTS_ON,
    COVERS_OPEN: COVERS_OPEN,
    OPENINGS_COUNT: OPENINGS_OPEN,
    PERSONS_HOME: PERSONS_HOME,
}


async def async_setup_entry(
    hass: HomeAssistant, entry: UzConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    async_add_entities(UzCountSensor(entry, entry.runtime_data, key, group) for key, group in SENSORS.items())
    async_add_entities(UzReportSensor(entry, key) for key in REPORTS)
    async_add_entities([UzShutterConfigSensor(entry)])


class UzCountSensor(UzEntity, SensorEntity):
    """Anzahl der Entitäten einer Gruppe."""

    _attr_state_class = SensorStateClass.MEASUREMENT

    @property
    def native_value(self) -> int:
        return len(self._entities)


class UzReportSensor(RestoreEntity, SensorEntity):
    """Letzter Bericht eines Agenten: Zustand = Zeitpunkt, Titel und Text als Attribute."""

    _attr_has_entity_name = True
    _attr_should_poll = False
    _attr_device_class = SensorDeviceClass.TIMESTAMP
    # Langer Text gehört nicht in die Verlaufsdatenbank
    _unrecorded_attributes = frozenset({"title", "message"})

    def __init__(self, entry, key: str) -> None:
        self._key = key
        self._attr_translation_key = key
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)}, name="Unser Zuhause", entry_type=DeviceEntryType.SERVICE
        )
        self._updated: datetime | None = None
        self._title = ""
        self._message = ""

    @property
    def native_value(self) -> datetime | None:
        return self._updated

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {"title": self._title, "message": self._message}

    async def async_added_to_hass(self) -> None:
        if (last := await self.async_get_last_state()) is not None:
            if last.state not in ("unknown", "unavailable"):
                self._updated = dt_util.parse_datetime(last.state)
            self._title = last.attributes.get("title", "")
            self._message = last.attributes.get("message", "")
        self.async_on_remove(async_dispatcher_connect(self.hass, report_signal(self._key), self._async_set))

    @callback
    def _async_set(self, title: str, message: str) -> None:
        self._updated = dt_util.utcnow()
        self._title = title
        self._message = message
        self.async_write_ha_state()


class UzShutterConfigSensor(SensorEntity):
    """Einstellungen und Sonnenzeiten für den Rollladen-Blueprint.

    Zustand = Zahl der Himmelsrichtungen mit Label.
    """

    _attr_has_entity_name = True
    _attr_should_poll = False
    _attr_translation_key = SHUTTER_CONFIG
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, entry: UzConfigEntry) -> None:
        self._attr_unique_id = f"{entry.entry_id}_{SHUTTER_CONFIG}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)}, name="Unser Zuhause", entry_type=DeviceEntryType.SERVICE
        )
        labels = {d: list(entry.options.get(key) or []) for d, key in CONF_DIRECTION_LABELS.items()}
        self._attr_native_value = sum(1 for value in labels.values() if value)
        # Geänderte Einstellungen laden die Integration neu, daher reicht das einmalige Setzen.
        self._settings = {
            "uz_type": SHUTTER_TYPE,
            "holidays": list(entry.options.get(CONF_HOLIDAYS) or []),
            "season_entity": entry.options.get(CONF_SEASON) or "",
            **labels,
        }

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {**self._settings, **self._sun_times}

    async def async_added_to_hass(self) -> None:
        self._update_sun_times()
        self.async_on_remove(
            async_track_time_change(self.hass, self._async_refresh, hour=0, minute=0, second=0)
        )
        # Standort oder Zeitzone geändert
        self.async_on_remove(self.hass.bus.async_listen(EVENT_CORE_CONFIG_UPDATE, self._async_refresh))

    def _update_sun_times(self) -> None:
        """Sonnenauf- und -untergang von heute; None, wenn es keinen gibt (Polargebiete)."""
        today = dt_util.now().date()
        times = {}
        for key, event in (("sunrise", SUN_EVENT_SUNRISE), ("sunset", SUN_EVENT_SUNSET)):
            value = get_astral_event_date(self.hass, event, today)
            times[key] = value.isoformat() if value else None
        self._sun_times = times

    @callback
    def _async_refresh(self, _: datetime | Event) -> None:
        self._update_sun_times()
        self.async_write_ha_state()
