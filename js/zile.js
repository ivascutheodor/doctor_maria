// What Maria did on each day: the data behind the calendar.
//
// One small record per calendar day, kept under its date ("2026-12-25"). A day is only
// ever added to, never cleared, so nothing here can reset. Days without a record are
// simply empty; the game never counts "missed" days or streaks.
//
// This file knows only the data. How it looks is in calendar.js.

import { s } from "./stare.js";
import { azi, rng, alege, plusZile } from "./aleator.js";

// The calendar begins on Christmas Day, when Maria gets the game (Theo, 2026-12-23).
// Days before it (from building and testing) are not recorded and not shown.
export const INCEPUT = "2026-12-25";

// The kinds of stickers (their drawings are in calendar.js).
export const ABTIBILDE = ["labuta", "bradut", "inima", "eprubeta", "stea", "fulg", "floare", "stetoscop"];

// Which sticker a day gets: random, but seeded with the date, so it never changes
// afterwards. It is never the same as the day before.
function abtibildPentru(zi, zile) {
  const ieri = zile[plusZile(zi, -1)]?.abtibild;
  return alege(ABTIBILDE.filter((a) => a !== ieri), rng(`abtibild:${zi}`));
}

const ziNoua = () => ({ clinica: 0, laborator: 0, prima: 0, controale: 0, pachete: [] });

// All the days. The first time this runs on an older save, it rebuilds the past from
// the solved cases, which already carry their date ("cand"). This is called a migration:
// old data is turned into the new shape once, so Maria's earlier days are not lost.
export function zile() {
  const st = s();
  if (!st.calendar) {
    st.calendar = {};
    const vechi = Object.entries(st.cazuri).filter(([, c]) => c.rezolvat && c.cand >= INCEPUT);
    vechi.sort((a, b) => a[1].cand.localeCompare(b[1].cand));
    for (const [id, c] of vechi) {
      const z = (st.calendar[c.cand] ||= ziNoua());
      z[id.startsWith("chim") ? "laborator" : "clinica"]++;
      if (c.prima) z.prima++;
      z.abtibild ||= abtibildPentru(c.cand, st.calendar);
    }
  }
  // dates written as "2026-12-25" sort like words, so < means "earlier"
  for (const zi of Object.keys(st.calendar)) if (zi < INCEPUT) delete st.calendar[zi];
  return st.calendar;
}

// Called after every solved case. Returns true when this case earned today's sticker.
export function noteazaCaz({ loc, prima, control, primulControl, pachete }) {
  const toate = zile();
  const zi = azi();
  if (zi < INCEPUT) return false;
  const z = (toate[zi] = { ...ziNoua(), ...toate[zi] });
  z[loc]++;
  if (prima) z.prima++;
  if (control) z.controale++;
  if (primulControl) z.primulControl = true;
  z.pachete.push(...pachete);
  if (z.abtibild) return false;
  z.abtibild = abtibildPentru(zi, toate);
  z.nou = true;              // not seen yet: it gets pasted in front of her eyes
  return true;
}
