"""The only module that reaches PitterPatter: hass.data["pitterpatter"]["api"], fetched anew at every use, so a reload of
PitterPatter's code never leaves this holding the old one."""

# What the api must have for this add-on to run.
NEEDS = ("tuning", "sections", "layout_version", "state", "device_trackers", "tap", "edit_sections", "register_hook",
         "register_tuning", "register_command", "room_polygons", "floor_frame")

_hass = None


def bind(hass) -> None:
    global _hass
    _hass = hass


def api():
    """PitterPatter's interface while it is set up, else None."""
    return ((_hass.data.get("pitterpatter") if _hass is not None else None) or {}).get("api")


def ready(found) -> bool:
    return all(callable(getattr(found, name, None)) for name in NEEDS)


def tuning(layout, name):
    """The setting as the stored layout has it: ``layout`` is what the core's code read it from, and has none here."""
    return api().tuning(name)


def floors() -> list:
    return api().sections("floor").get("floor") or []


def rooms(floor):
    """A lookup, (x, y) to the first room drawn there or None, over rings read once: the heat map asks for thousands of
    points. Stricter than api.room_at, which also takes a point just outside a wall."""
    drawn = [(name, [tuple(ring) for ring in _rings(shape)]) for name, shape, no_go in api().room_polygons(floor) if not no_go]
    return lambda x, y: next((name for name, rings in drawn if sum(_inside(x, y, ring) for ring in rings) % 2), None)


def room_at(floor, x, y):
    return rooms(floor)(x, y)


def _rings(shape):
    """Every outline and hole. A room drawn across itself comes repaired, in parts; one in a straight line has none."""
    if hasattr(shape, "geoms"):
        for part in shape.geoms:
            yield from _rings(part)
    elif hasattr(shape, "exterior"):
        yield shape.exterior.coords
        yield from (hole.coords for hole in shape.interiors)


def _inside(x, y, ring) -> bool:
    """PitterPatter's own ray cast (_point_in_ring), so a cell on a wall keeps the room it had."""
    inside = False
    n = len(ring)
    for i in range(n):
        x1, y1 = ring[i]
        x2, y2 = ring[(i + 1) % n]
        if (y1 > y) != (y2 > y):
            if x <= x1 + (y - y1) * (x2 - x1) / (y2 - y1):
                inside = not inside
    return inside


def layout_version():
    return api().layout_version()


def frame_moved_at(floor) -> float:
    return api().floor_frame(floor)[1]


def state(hass, entity_id):
    return api().state(entity_id)


def device_trackers():
    return api().device_trackers()


def reads(name, default=None):
    """PitterPatter's recorder tap around a read of this add-on's, under the name the core's group had."""
    def wrap(fn):
        def call(*args):
            return api().tap("reads", name, fn, default=default)(*args)
        return call
    return wrap
