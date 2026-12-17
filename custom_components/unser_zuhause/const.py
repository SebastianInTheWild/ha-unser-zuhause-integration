"""Konstanten der Integration Unser Zuhause."""

DOMAIN = "unser_zuhause"

CONF_EXCLUDE_LABEL = "exclude_label"
CONF_EXCLUDE_ENTITIES = "exclude_entities"
CONF_COVER_CLASSES = "cover_classes"
CONF_OPENING_CLASSES = "opening_classes"

# Einstellungen für den Rollladen-Blueprint
CONF_HOLIDAYS = "holiday_calendars"
CONF_SEASON = "season_sensor"
DIRECTIONS = ["north", "east", "south", "west"]
CONF_DIRECTION_LABELS = {d: f"labels_{d}" for d in DIRECTIONS}
# Sensor, aus dem der Blueprint liest; er findet ihn über das Attribut uz_type
SHUTTER_CONFIG = "shutter_config"
SHUTTER_TYPE = "shutters"

# Rollos ohne Geräteklasse zählen als "other"
COVER_CLASSES = ["shutter", "blind", "shade", "curtain", "awning", "window", "garage", "gate", "door", "damper", "other"]
OPENING_CLASSES = ["window", "door", "garage_door", "opening"]

DEFAULT_OPTIONS = {
    CONF_EXCLUDE_LABEL: "no_dboard",
    CONF_EXCLUDE_ENTITIES: [],
    CONF_COVER_CLASSES: ["shutter", "blind", "shade", "curtain", "awning", "window", "other"],
    # "opening" ist zu allgemein (z. B. Tankerkönig: Tankstelle geöffnet), daher nur auf Wunsch
    CONF_OPENING_CLASSES: ["window", "door", "garage_door"],
    CONF_HOLIDAYS: [],
    CONF_SEASON: "",
    **{key: [] for key in CONF_DIRECTION_LABELS.values()},
}

# Schlüssel der Sensoren (translation_key). Die Strategy findet die Sensoren darüber.
LIGHTS_ON = "lights_on"
COVERS_OPEN = "covers_open"
OPENINGS_OPEN = "openings_open"
OPENINGS_COUNT = "openings_count"
PERSONS_HOME = "persons_home"
HOUSE_MODE = "house_mode"

# Hausmodus: Werte stehen in <config>/unser_zuhause/hausmodus.txt (wird beim ersten Start angelegt)
HOUSE_MODES_FILE = "hausmodus.txt"
DEFAULT_HOUSE_MODES = ["anwesend", "abwesend"]

# Berichte von Agenten: je Bericht ein Sensor (translation_key), gefüllt über unser_zuhause.set_report
ENERGY_COACH = "energy_coach"
REPORTS = [ENERGY_COACH]
SERVICE_SET_REPORT = "set_report"

# Aktion unser_zuhause.notify: Push an Personen (Handys über den angemeldeten Benutzer)
SERVICE_NOTIFY = "notify"
