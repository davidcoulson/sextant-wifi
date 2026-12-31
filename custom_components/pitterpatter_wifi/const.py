"""Names and versions; imports nothing, so the config flow loads quickly."""
DOMAIN = "pitterpatter_wifi"

# The integration this one adds to, and the oldest release and the interface versions (its api.py) it works with.
PARENT = "pitterpatter"
PARENT_NAME = "PitterPatter"
PARENT_URL = "https://github.com/davidcoulson/pitterpatter"
# shortcut: a guess at the release that brings the interface link.py names; set it to that release before publishing.
MIN_PITTERPATTER = "2026.12.29.1"
INTERFACES = (1,)
# The classes a pet's things have (the core's rooms.py): a pet owns no phone.
PET_CLASSES = frozenset({"cat", "dog", "paw"})
# The store keeps the name it has in the core.
HEAT_KEY = "pitterpatter_wifi_heat"
HEAT_VERSION = 1
