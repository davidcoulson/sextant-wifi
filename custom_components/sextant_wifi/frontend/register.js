// Into the panel's slots (the core's sextant-addons.js says how): under the core's own ids, so while Sextant still has
// its Wi-Fi parts these take their places.
export function register(kind, item) {
  const addons = (globalThis.sextantAddons ||= { interface: 1, pictures: [] });
  const list = (addons[kind] ||= []);
  const at = list.findIndex((r) => r?.id === item.id);
  if (at < 0) list.push(item);
  else list[at] = item;
  window.dispatchEvent(new Event("sextant-addons"));
}
