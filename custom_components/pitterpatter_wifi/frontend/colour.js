// Two colour helpers, copied from the core's pitterpatter-map.js: an add-on imports nothing from the core's versioned path.
export function signalColour(dbm, alpha = 1) {
  const t = Math.max(0, Math.min(1, (Number(dbm) + 80) / 30));
  return `hsla(${Math.round(t * 125)}, 72%, 46%, ${alpha})`;
}

export function hslRgb(h, sat, l) {
  const a = sat * Math.min(l, 1 - l);
  const f = (n) => { const k = (n + h / 30) % 12; return Math.round(255 * (l - a * Math.max(-1, Math.min(k - 3, 9 - k, 1)))); };
  return [f(0), f(8), f(4)];
}
