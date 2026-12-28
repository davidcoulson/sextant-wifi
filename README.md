# Sextant: Wi-Fi

Uses what a UniFi controller knows of the phones and watches in the house, for
[Sextant](https://github.com/davidcoulson/sextant), which shows where people,
pets and things are, in Home Assistant.

- **Presence:** a person whose phone is on the house Wi-Fi counts as home when
  Bluetooth has lost them.
- **A floor hint:** the access point a phone is on sways the floor of that
  person's phone and watch. Its weight is *Wi-Fi floor hint* on the Tuning page.
- **A signal map:** where the Wi-Fi is weak, from the readings of the proxies
  and phones (admins only).
- **Access points on the plan:** place them on the Edit page.

## What it needs

- Sextant 2026.12.29.1 or later, installed and set up. If it is missing or too
  old, Sextant: Wi-Fi waits and Repairs says what to do.
- Home Assistant 2026.10.0 or later.
- The UniFi Network integration.

## Install

1. In the Home Assistant Marketplace, add
   `https://github.com/davidcoulson/sextant-wifi` as a custom repository of the
   type Integration, and download it.
2. Restart Home Assistant.
3. Under Settings > Devices & services, add **Sextant: Wi-Fi**. There is nothing
   to fill in.
4. Refresh the browser.

Whose phone is whose, the placed access points, what was learned and the signal
map are the ones Sextant already has; nothing moves.

## While it is not loaded

A person who was home on Wi-Fi alone when the add-on stopped (disabled, or its
set-up failing) reads away on their tracker after a minute. The events still
count them home for up to an hour, then take up what the tracker says, telling
nothing. So `sextant_everyone_left` can be missed: if the last other person
leaves within that hour and the one held had in fact left too, it never fires.

The events hold only someone whom Wi-Fi alone had at home. While the add-on is
not running (for more than about six minutes):

- Someone at home whom GPS does not place there, and whom Bluetooth has not heard
  for 15 minutes, is told as left, and as arrived when they are seen again.
- Someone who comes home on Wi-Fi alone is told as arrived only when Bluetooth,
  GPS or Wi-Fi sees them. Until then `sextant_everyone_left` can be told while
  they are in.

After more than an hour like that and then a restart of Home Assistant, someone
who comes home on Bluetooth or GPS in the first five minutes gets no
`sextant_person_arrived`.

## Known limits

- While the UniFi controller cannot be reached, its trackers are unavailable. That
  counts as Wi-Fi not being read, not as everyone having left, and the same holds
  as while the add-on is not loaded.
- After more than a minute in which Wi-Fi cannot be read, a real departure can be
  told up to six minutes late, and not at all if they are back by then. For
  someone the events hold at home, it can come when Wi-Fi returns, up to an hour
  late.
- If one of a person's trackers is unavailable and another says they are not home,
  the first is waited for, for up to 45 seconds from when it went (again after a
  restart), so their departure is told that much later at most.
- Someone who leaves while the controller is out of reach for more than an hour is
  not told as left.
- After more than about six minutes out of reach, someone at home whose tracker
  first comes back as not home is told as left, and later as arrived.
- If Home Assistant restarts while the controller is out of reach, and that lasts over
  five minutes, someone whose tracker has no state yet can be told as left.
- If the add-on's set-up fails partway, up to ten minutes of signal map samples
  not yet saved can be lost.
- Around the change between Sextant and the add-on, one router reading can count
  twice in the signal map.

## Removing

Delete the **Sextant: Wi-Fi** entry under Settings > Devices & services, then
remove the download in the Marketplace. Sextant then does the Wi-Fi work itself
again, as before the add-on. A later Sextant release will take its own Wi-Fi
part out; from then on, removing this add-on ends it. The stored settings stay.

## Problems and source

Report problems at [Sextant's issues](https://github.com/davidcoulson/sextant/issues).
This repository is built from `addons/sextant_wifi` in
[Sextant's](https://github.com/davidcoulson/sextant), so send changes there.
