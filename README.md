# PitterPatter: Wi-Fi

Uses what a UniFi controller knows of the phones and watches in the house, for
[PitterPatter](https://github.com/davidcoulson/pitterpatter), which shows where people,
pets and things are, in Home Assistant.

- **Presence:** a person whose phone or watch is on the house Wi-Fi counts as home when
  Bluetooth has lost them.
- **A floor hint:** the access point a phone is on sways the floor of that
  person's phone and watch. Its weight is *Wi-Fi floor hint* on the Tuning page.
- **A signal map:** where the Wi-Fi is weak, from the readings of the proxies
  and phones (admins only).
- **Access points on the plan:** place them on the Edit page.

Without it nobody is placed by Wi-Fi.

## What it needs

- PitterPatter 2026.12.29.1 or later, installed and set up. If it is missing or too
  old, PitterPatter: Wi-Fi waits and Repairs says what to do.
- Home Assistant 2026.10.0 or later.
- The UniFi Network integration. It gives a `device_tracker` for each Wi-Fi
  client with the access point it is on. Turn those trackers on for the phones
  and watches only (UniFi: *Configure → Create entities from network clients*).
  Another router integration whose trackers have `source_type: router` and an
  `ap_mac` attribute can also place people, but the signal map needs UniFi's
  readings.

## Install

1. In the Home Assistant Marketplace, add
   `https://github.com/davidcoulson/pitterpatter-wifi` as a custom repository of the
   type Integration, and download it.
2. Restart Home Assistant.
3. Under Settings > Devices & services, add **PitterPatter: Wi-Fi**. There is nothing
   to fill in.
4. Refresh the browser.

Whose phone is whose, the placed access points, what was learned and the signal
map are the ones PitterPatter already has; nothing moves.

## Keeping people home

When PitterPatter has lost someone (not heard over Bluetooth for long enough to count
as away), a phone or watch of theirs that is still joined to one of the house's
Wi-Fi access points keeps them home, however quiet its Bluetooth has gone. This
comes ahead of GPS. Their location sensor then reads:

- `source: wifi`, and the location `home`: an access point's room is a guess, so
  no room is given;
- the floor that access point has been learned to mean;
- `access_point`, naming it, and `via`, the Wi-Fi tracker.

Wi-Fi that would start a new visit (an arrival) must read home for
`wifi_confirm_secs` (5 minutes) first, since a router holds a client for minutes
after it left. A visit already under way is carried on at once. There is no wait
in the first five minutes after a restart, nor, once Wi-Fi can be read again
after a gap, for someone it had been keeping home. Their `device_tracker.<person>_pitterpatter` reads `home` with
source type `router`.

With [PitterPatter: People](https://github.com/davidcoulson/pitterpatter-people) as well,
a GPS fix outside the home zone and at least `gps_leave_m` (200 m) from home
(after taking off its accuracy), made more than 10 s after the access point last
heard the phone, overrules Wi-Fi that still reads home. Each phone and watch is
judged on its own, so a watch heard since can still keep them home.
"Last heard" is UniFi's `last_seen`, less its `idletime` once the phone has been
idle for 90 s.

## Whose phone is whose

PitterPatter matches phones and watches to people by itself. The Household page
shows the result under each person, in the row *Wi-Fi keeps them home* (pets have
none, and the row is absent while there is no tracker to choose from).

- While a person is placed by Bluetooth, each Wi-Fi tracker is scored by whether
  its access point's place agrees with where that person is. A tracker that
  agrees with one person far more than with anyone else is matched to them. The
  card shows it as *learned*, with a tick to keep it.
- One whose name has a person's first name as a whole word (the controller's
  "Alex's Phone") is matched at once (*by name*), if the name is at least three
  letters and only one person has it.
- Pick from the list to decide for yourself. Your choice wins over any match.
- The cross removes a tracker, and PitterPatter stops matching it to anyone: a laptop
  that is online says nothing about where you are. Pick it from the list to
  bring it back.

## Access points

The **Wi-Fi** tool on the Edit page (under More tools) places the house's access
points on the plan. Pick one from the list (every access point the controller
knows, with the HA area its device is in; there is a search box), then click
where it is mounted. The list then empties again, so pick the next one before the
next click. An access point that is already placed shows as placed, with its
floor if that is another one. Drag a placed one to move it.

Select one and its card says whether the controller has it online, how many clients
are on it now, which of the people's phones and watches are among them, and where
people have been while their phone was on it. When that is mostly another floor,
the card asks whether it is on the right one.

PitterPatter never takes a position from an access point: a phone's Wi-Fi association says which
access point it is on, not how far away it is. A placed access point does two
things:

- **It says where it is.** PitterPatter learns each access point's footprint: the
  floors and rooms people are in, by Bluetooth, while on it. So a wall unit
  under a bedroom learns to mean both floors. Until it has forty updates, the
  floor and room it stands for are the ones it is placed in, else the HA area its
  device is in.
- **It is on the map.** The Live page draws placed access points (the **Wi-Fi**
  switch in Map look, with **Expert** on) as round blue markers with the Wi-Fi fan in them, so they
  are not mistaken for proxies. Point at one, or tap it on a phone, for its name
  and client count. An offline access point is red, and one the controller no
  longer lists (replaced or removed) is orange.

With **Expert** and **Signal lines** on, a phone or watch also gets a dashed line to the access
point it is joined to, when its owner's Wi-Fi tracker of the same kind is on an
access point placed on the floor shown.

The access point a person's **phone** is on also sways the floor of that person's
phone and watch a little (`wifi_floor_weight`, see [Settings](#settings)), with
the footprint deciding how much a given access point can say. A watch's access
point is ignored: watches stay on one long after leaving it.

## Wi-Fi signal map

The **Signal** switch in Map look on the Live page (admins only, with **Expert** on) colours the
plan in one-metre squares by what the Wi-Fi is actually like there. The readings
are what the UniFi controller reports for each wireless client: the signal its
access point hears from it, in dBm. They are placed where PitterPatter knows the
client is:

- **The proxies on the Wi-Fi**, where they are placed. An ESP32's Bluetooth
  address is its Wi-Fi address plus two, which is how each proxy is matched to
  its Wi-Fi client. A proxy on Ethernet adds nothing.
- **Each person's phone and watch** (the Wi-Fi trackers under their name in Household),
  where their Bluetooth fix is at the time. A reading is used only when the fix
  is under 15 seconds old, and only when the person has exactly one phone (or one
  watch) with a fix.

Each client gives at most one sample every 30 seconds, pooled in one-metre
squares. The map has three views, all drawn as a continuous picture at 10 cm and
kept inside the rooms:

- **Estimated** fills the whole floor. Each placed access point gets a model
  fitted to the squares measured on it. Its signal falls with distance, loses a
  fixed amount at each wall the straight line crosses (the room outlines stand in
  for walls) and more for each floor. Near measured squares the model is pulled
  to what was measured. The map shows the strongest access point at each point,
  solid where it was measured and faded where only the model says. The legend
  says how far the model typically is from the measurements.
- **Measured** shows only what was measured: a soft spot around each square.
- **Access point** colours those spots by the access point clients were on. That
  shows where clients hand over, and where one clings to an access point a floor
  away. Estimated says which access point is strongest at a point; this view says
  which one clients actually used there.

Each sample keeps its Wi-Fi band (2.4, 5 or 6 GHz, as the controller reports
it). The bands travel differently, since 2.4 GHz goes through walls far better,
and they come from different devices: every ESP32 proxy is on 2.4 GHz, while
phones are mostly on 5 or 6. Each band therefore gets its own model once it has
a dozen usable measured squares (on placed access points). While no band has
that many, the squares are fitted together. The **Band** choice in the legend
keeps the map, the estimate and the room table to one band. **All** shows the
strongest access point and band at each point.

Point at the map, or tap it, for the reading there. In Estimated it gives the
strongest access point and whether the point was measured nearby or is only the
model's estimate.

The model is computed on a half-metre grid and refitted at most every five
minutes. A phone's position is good to a metre or two, so a finer grid would
only add noise. The 10 cm picture is interpolated from it. Expect the estimate
to be rough at first. Most squares are fixed proxies, and a proxy's own transmit
strength differs from the next model's by as much as 10 dB. A device that never
moves can't be told apart from where it is, so the walls and floors are held
near ordinary values (4 dB a wall, 15 dB a floor) until phones and watches
walking about pin them down.

The proxies fill their own squares within minutes, and phones and watches fill
the rooms people use over a few days. Everything is the signal to the access
point a client is on, not to every access point in reach.

Devices differ: a watch transmits less than a phone, and a phone in a pocket
less than one in a hand. Each phone's and watch's typical offset from the
proxies in the same square is learned (up to 15 dB) and taken off its samples.

The **Wi-Fi signal by room** card on the [Proxies](https://github.com/davidcoulson/pitterpatter/blob/main/docs/proxies.md) page (admins)
ranks the rooms by the median of their signal squares, weakest first. Each row
shows the weakest square and the access point most squares are on. Below the
table are the sample count, each device's learned offset, and **Start over**,
which drops every sample. Use it after moving or replacing an access point.

## Settings

| Setting | Default | What it does |
|---|---|---|
| `wifi_floor_weight` (*Wi-Fi floor hint* on the Tuning page) | 0.25 | How much the access point a person's phone is on sways their floor: a floor it never means scores this much less; 0 = off. Range 0 to 1 |

`wifi_confirm_secs`, above, is one of
[PitterPatter's own settings](https://github.com/davidcoulson/pitterpatter/blob/main/docs/tuning.md#tuning-reference).

## Commands

Over Home Assistant's websocket, all for admins: `pitterpatter/person/wifi/set`
(`person`, `trackers`, optional `ignore`), `pitterpatter/wifi/heat` (all optional:
`floor`, `band`, `field` to include the estimate) and `pitterpatter/wifi/heat/clear`.

## While it is not loaded

The arrival and departure events named here and under Known limits come with
[PitterPatter: People](https://github.com/davidcoulson/pitterpatter-people); without it
there are none.

A person who was home on Wi-Fi alone when the add-on stopped (disabled, or its
set-up failing) reads away on their tracker after a minute. The events still
count them home for up to an hour, then take up what the tracker says, telling
nothing. So `pitterpatter_everyone_left` can be missed: if the last other person
leaves within that hour and the one held had in fact left too, it never fires.

The events hold only someone whom Wi-Fi alone had at home. While the add-on is
not running (for more than about six minutes):

- Someone at home whom GPS does not place there, and whom Bluetooth has not heard
  for 15 minutes, is told as left, and as arrived when they are seen again.
- Someone who comes home on Wi-Fi alone is told as arrived only when Bluetooth,
  GPS or Wi-Fi sees them. Until then `pitterpatter_everyone_left` can be told while
  they are in.

After more than an hour like that and then a restart of Home Assistant, someone
who comes home on Bluetooth or GPS in the first five minutes gets no
`pitterpatter_person_arrived`.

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
- Around the change between PitterPatter and the add-on, one router reading can count
  twice in the signal map.

## Removing

Delete the **PitterPatter: Wi-Fi** entry under Settings > Devices & services, then
remove the download in the Marketplace. Nobody is then placed by
Wi-Fi, and the access points and the signal map are no longer shown. What is
stored stays, for when you add it again. An older PitterPatter, from before Wi-Fi moved into
this add-on, does the Wi-Fi work itself again instead.

## Problems and source

Report problems at [PitterPatter's issues](https://github.com/davidcoulson/pitterpatter/issues).
This repository is built from `addons/pitterpatter_wifi` in
[PitterPatter's](https://github.com/davidcoulson/pitterpatter), so send changes there.
