"""Names and versions; imports nothing, so the config flow loads quickly."""
DOMAIN = "sextant_wifi"

# The integration this one adds to, and the oldest release and the interface versions (its api.py) it works with.
PARENT = "sextant"
PARENT_NAME = "Sextant"
PARENT_URL = "https://github.com/davidcoulson/sextant"
# shortcut: a guess at the release that brings the interface link.py names; set it to that release before publishing.
MIN_SEXTANT = "2026.12.28.2"
INTERFACES = (1,)
# The classes a pet's things have (the core's rooms.py): a pet owns no phone.
PET_CLASSES = frozenset({"cat", "dog", "paw"})
# The store keeps the name it has in the core.
HEAT_KEY = "sextant_wifi_heat"
HEAT_VERSION = 1
