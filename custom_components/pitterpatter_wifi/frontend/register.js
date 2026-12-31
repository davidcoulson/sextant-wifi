// Into the panel's slots (the core's pitterpatter-addons.js says how): under the core's own ids, so while PitterPatter still has
// its Wi-Fi parts these take their places.
export function register(kind, item) {
  const addons = (globalThis.pitterpatterAddons ||= { interface: 1, pictures: [] });
  const list = (addons[kind] ||= []);
  const at = list.findIndex((r) => r?.id === item.id);
  if (at < 0) list.push(item);
  else list[at] = item;
  window.dispatchEvent(new Event("pitterpatter-addons"));
}
