"""PitterPatter: Wi-Fi, an add-on to PitterPatter.

It imports nothing from PitterPatter: it asks the object in hass.data["pitterpatter"]["api"], fetched anew each time (link.py),
so a reload of PitterPatter's code never leaves it holding the old one.
"""
import json
import contextlib
import logging
from pathlib import Path

from homeassistant.config_entries import SIGNAL_CONFIG_ENTRY_CHANGED, ConfigEntryChange, ConfigEntryState
from homeassistant.const import EVENT_HOMEASSISTANT_STOP
from homeassistant.core import callback
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.dispatcher import async_dispatcher_connect

from . import commands, engine, link, requires, resources  # here: a first import in a coroutine blocks the event loop
from .const import DOMAIN, INTERFACES, MIN_PITTERPATTER, PARENT, PARENT_NAME, PARENT_URL

_LOGGER = logging.getLogger(__name__)

# The version this module's code is, read at import (which runs in the import executor).
_CODE_VERSION = json.loads((Path(__file__).parent / "manifest.json").read_text())["version"]

_HALFWAY = (ConfigEntryState.SETUP_IN_PROGRESS, ConfigEntryState.UNLOAD_IN_PROGRESS)


def _parent_entries(hass) -> list:
    return hass.config_entries.async_entries(PARENT, include_ignore=False, include_disabled=False)


async def check_parent(hass) -> bool:
    """Whether a PitterPatter this add-on can use is running; when not, Repairs says what to do about it."""
    link.bind(hass)
    # Read first, so nothing changes between the verdict and what the caller does with it.
    on_disk = await hass.async_add_executor_job(
        requires.read_manifest_version, hass.config.path(f"custom_components/{PARENT}/manifest.json"))
    entries, api = _parent_entries(hass), link.api()
    if not entries:
        state = "missing"
    # By its state, not the flag "pitterpatter_reloading": that is still set when hot_reload fires.
    elif not any(entry.state is ConfigEntryState.LOADED for entry in entries):
        return False   # starting, or failed, which Home Assistant shows itself: the notice stays as it is
    elif api is not None and api.interface > max(INTERFACES):
        state = "too_new"
    elif (api is None or api.interface not in INTERFACES or not link.ready(api)
          or requires.verdict(True, api.release, MIN_PITTERPATTER) != "ok"):
        have = requires.parse_version(on_disk)
        # The update is there but the old code still runs: updating again would not help.
        state = "not_loaded" if have is not None and have >= requires.parse_version(MIN_PITTERPATTER) else "too_old"
    else:
        state = "ok"
    return requires.report(hass, domain=DOMAIN, needs=PARENT, name=PARENT_NAME, url=PARENT_URL, state=state,
                           installed=on_disk if api is None else api.release, minimum=MIN_PITTERPATTER)


def _clear_marketplace_restart(hass) -> None:
    """Drop Marketplace's "restart to finish the update" repair once that version runs: it cannot see reload_code."""
    for (domain, issue_id), issue in list(ir.async_get(hass).issues.items()):
        if (domain == "marketplace" and issue_id.startswith("restart_required_")
                and issue.issue_domain == DOMAIN and issue_id.endswith(f"/{_CODE_VERSION}")):
            ir.async_delete_issue(hass, domain, issue_id)


async def _save_heat(hass) -> None:
    try:
        await engine.save_heat(hass)
    except Exception as e:  # noqa: BLE001 - kept in memory until a reload; the next save writes it
        _LOGGER.warning("Could not save the Wi-Fi signal map: %s", e)


class PresenceSource:
    """What PitterPatter asks of Wi-Fi: in its person cycle, and at its own saves of the signal map and runtime state."""

    begin = staticmethod(engine.begin)
    word = staticmethod(engine._wifi_for)
    learn = staticmethod(engine.learn)
    sample = staticmethod(engine._wifi_heat_cycle)
    save = staticmethod(_save_heat)

    @staticmethod
    def clients(hass) -> dict:
        """{mac: its record} for the trackers matched to people this cycle."""
        return engine._unifi_clients(hass) or {}

    @staticmethod
    def state() -> dict:
        return engine._wifi_store

    @staticmethod
    def restore(saved) -> None:
        saved = dict(saved or {})
        engine._unavailable_since.clear()   # who served until now did not keep it
        if heat := saved.pop("heat", None):   # the core's map, with what it had not saved: newer than the one read
            engine._wifi_heat = heat
        engine._wifi_store.update(saved)


def _register(hass, api, entry, removers: list) -> None:
    """Hand PitterPatter everything it asks Wi-Fi for. Each call gives back a remover, run when the entry unloads."""
    def keep(remove) -> None:
        removers.append(remove)   # for a setup that fails: that one is never unloaded
        entry.async_on_unload(remove)   # a second call does nothing

    def floor_moved(floor) -> None:
        engine._wifi_floor_moved(floor)
        hass.async_create_task(_save_heat(hass))

    keep(api.register_tuning(DOMAIN, engine.TUNING))
    def floor_renamed(old, new) -> None:
        engine._wifi_floor_renamed(old, new)
        hass.async_create_task(_save_heat(hass))

    with contextlib.suppress(ValueError):   # a PitterPatter from before floors could be renamed
        keep(api.register_hook(DOMAIN, "floor_renamed", floor_renamed))
    keep(api.register_hook(DOMAIN, "floor_factors", engine._wifi_floor_factors))
    keep(api.register_hook(DOMAIN, "floor_moved", floor_moved))
    keep(api.register_hook(DOMAIN, "floor_cells", engine.floor_cells))
    keep(api.register_hook(DOMAIN, "presence", PresenceSource()))   # and is handed what was learned before it came
    keep(api.register_hook(DOMAIN, "payload", lambda what: engine.payload(hass, what)))
    keep(api.register_command("pitterpatter/person/wifi/set", commands.person_set))
    keep(api.register_command("pitterpatter/wifi/heat", commands.heat))
    keep(api.register_command("pitterpatter/wifi/heat/clear", commands.heat_clear))


async def async_setup_entry(hass, entry) -> bool:
    """Set up, or wait for PitterPatter: Home Assistant tries again by itself."""
    if not await check_parent(hass):
        raise ConfigEntryNotReady("Waiting for a PitterPatter that this version can use; if PitterPatter is running, see Repairs")
    await hass.data["pitterpatter"]["api"].take_over(DOMAIN, entry)   # an install from before the rename: its entry's devices and entities
    _clear_marketplace_restart(hass)

    async def _check_again() -> None:
        # Halfway through a setup or unload there is no verdict yet, and its end is another change.
        if not await check_parent(hass) and not any(e.state in _HALFWAY for e in _parent_entries(hass)):
            hass.config_entries.async_schedule_reload(entry.entry_id)   # and that setup waits

    @callback
    def _on_entry_change(change, changed) -> None:
        """Any integration's config entry was added, removed or changed state."""
        # An ordinary reload of PitterPatter passes through these states; a disabled one stays there.
        if changed.domain == PARENT and (change is not ConfigEntryChange.UPDATED or changed.disabled_by
                                         or changed.state not in (ConfigEntryState.NOT_LOADED, *_HALFWAY)):
            entry.async_create_background_task(hass, _check_again(), f"{DOMAIN} check {PARENT}")

    @callback
    def _on_hot_reload(event) -> None:
        if event.data.get("domain") == PARENT:
            entry.async_create_background_task(hass, _check_again(), f"{DOMAIN} check {PARENT}")

    entry.async_on_unload(async_dispatcher_connect(hass, SIGNAL_CONFIG_ENTRY_CHANGED, _on_entry_change))
    entry.async_on_unload(hass.bus.async_listen("hot_reload", _on_hot_reload))

    async def _on_stop(event) -> None:
        await _save_heat(hass)

    # Read before anything is registered: a save must never put an empty map over the stored one.
    try:
        await engine.load_heat(hass)
    except Exception as err:  # noqa: BLE001 - whatever stopped it, setup waits
        raise ConfigEntryNotReady(f"Could not read the Wi-Fi signal map: {err}") from err
    api = link.api()
    if api is None or api.interface not in INTERFACES:   # gone, or another one, while this waited
        raise ConfigEntryNotReady("Waiting for PitterPatter")
    removers = []
    try:
        _register(hass, api, entry, removers)
        entry.async_on_unload(hass.bus.async_listen(EVENT_HOMEASSISTANT_STOP, _on_stop))
        await resources.async_load(hass, entry, _CODE_VERSION)
    except BaseException:
        for remove in removers:
            remove()
        raise
    return True


async def async_unload_entry(hass, entry) -> bool:
    """The registrations go with entry.async_on_unload; the map is saved first."""
    await _save_heat(hass)
    return True


async def async_remove_entry(hass, entry) -> None:
    """Drop its notice, which one removed while it waited would leave until a restart."""
    ir.async_delete_issue(hass, DOMAIN, f"needs_{PARENT}")
