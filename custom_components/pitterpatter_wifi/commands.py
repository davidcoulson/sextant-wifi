"""The three websocket commands. PitterPatter keeps their schemas and the admin check; these do the work.
A ValueError is a refusal: PitterPatter sends it to the caller."""
import logging

from .const import DOMAIN
from . import engine, heat as heat_mod, link

_LOGGER = logging.getLogger(__name__)


async def person_set(hass, msg) -> dict:
    """A person's Wi-Fi client trackers (their phone, their watch). An empty list clears the choice. ``ignore`` names
    trackers to take off the person's saved list (``trackers`` is not read then) and to stop matching to anyone."""
    person = str(msg["person"])
    if not person.startswith("person."):
        raise ValueError("person must be a person.* entity")
    asked = list(dict.fromkeys(t for t in msg["trackers"] if isinstance(t, str) and t.startswith("device_tracker.")))
    ignore = {t for t in msg.get("ignore") or [] if t.startswith("device_tracker.")}
    out = {}

    def change(sections) -> None:
        table = sections.get("person_wifi") or {}
        trackers = asked
        if ignore:
            # A removal works from the saved list: two quick clicks each carry the list from before the other.
            saved = table.get(person)
            trackers = [t for t in (saved if isinstance(saved, list) else [saved]) if isinstance(t, str) and t not in ignore]
        if trackers:
            table[person] = trackers
        else:
            table.pop(person, None)
        chosen = {e for lst in table.values() for e in (lst if isinstance(lst, list) else [lst])}
        old = sections.get("wifi_ignored") if isinstance(sections.get("wifi_ignored"), list) else []
        ignored = sorted(({e for e in old if isinstance(e, str)} | ignore) - chosen)
        # An absent section is removed from the layout.
        for key, value in (("person_wifi", table), ("wifi_ignored", ignored)):
            if value:
                sections[key] = value
            else:
                sections.pop(key, None)
        out.update(person=person, trackers=trackers, ignored=ignored)

    await link.api().edit_sections(DOMAIN, change)
    return out


async def heat(hass, msg) -> dict:
    """The Wi-Fi signal map: one floor's cells when ``floor`` is given, every floor's rooms weakest first; with
    ``field``, also the estimated field for that floor. ``band`` keeps to one Wi-Fi band."""
    layout = {"floor": link.floors()}
    out = engine.wifi_heat_report(hass, layout, msg.get("floor"), msg.get("band"))
    if msg.get("field"):
        squares = engine.wifi_field_squares(layout)
        try:
            out["field"] = await hass.async_add_executor_job(engine.wifi_field, layout, msg.get("floor"), squares, None, msg.get("band"))
        except Exception as e:  # noqa: BLE001 - the measured map still stands without the estimate
            _LOGGER.warning("Wi-Fi signal field not computed: %s", e)
            out["field"] = None
    return out


async def heat_clear(hass, msg) -> dict:
    """Start the signal map over: after moving or replacing access points."""
    engine._wifi_heat.clear()
    engine._wifi_heat.update(heat_mod.new_store())
    await engine.save_heat(hass)
    return {"cleared": True}
