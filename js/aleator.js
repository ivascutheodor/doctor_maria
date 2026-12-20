// Seeded randomness ("aleator cu seed").
//
// Math.random() gives different numbers every time. A *seeded* generator gives the
// SAME sequence every time you start it with the same seed (a word or a number).
// We seed with the date + the case id, so if Maria reloads the game, today's
// patients and the order of the answers stay the same instead of reshuffling.

// Turns any text into a 32-bit number (a tiny hash function).
export function hash(text) {
  let h = 2166136261;
  for (let i = 0; i < text.length; i++) {
    h ^= text.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return h >>> 0;
}

// mulberry32: a small, fast, good-enough pseudo-random generator.
// Returns a function that gives numbers in [0, 1), like Math.random().
export function rng(seedText) {
  let a = hash(String(seedText));
  return function () {
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// Fisher–Yates shuffle: every order is equally likely. Returns a new array.
export function amesteca(lista, r) {
  const a = lista.slice();
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(r() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}

export function alege(lista, r) {
  return lista[Math.floor(r() * lista.length)];
}

// Today's date in Maria's own time zone, as "2026-12-25".
export function azi(d = new Date()) {
  const z = (n) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${z(d.getMonth() + 1)}-${z(d.getDate())}`;
}

export function zilePana(dela, panaLa) {
  return Math.round((new Date(panaLa + "T12:00") - new Date(dela + "T12:00")) / 86400000);
}

export function plusZile(zi, n) {
  const d = new Date(zi + "T12:00");
  d.setDate(d.getDate() + n);
  return azi(d);
}
