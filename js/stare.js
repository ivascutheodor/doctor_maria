// Saving progress ("salvarea").
//
// The whole game state is one plain object. After every change we turn it into
// text with JSON.stringify and store it in localStorage, a small key → text store
// that Safari keeps on the iPad. On the next launch we read it back with JSON.parse.
//
// Safari note: for normal websites, Safari may delete this storage after 7 days
// without a visit. Web apps added to the Home Screen are exempt, which is one more
// reason Maria should install the game with "Add to Home Screen".

const CHEIE = "clinica-lui-muffy";
const VERSIUNE = 1;

function stareNoua() {
  return {
    versiune: VERSIUNE,
    banuti: 0,
    inimioare: 0,
    capitole: {},   // chapter_id -> { pachete: how many packs are unlocked }
    cazuri: {},     // case id -> { prima: true/false (first try right?), rezolvat, cand, control }
    zi: null,       // clinic: { data, coada: [ids waiting today], facute: [ids done today] }
    lab: null,      // lab: the same shape, for today's chemistry samples
    istoric: [],    // the last few clinic cases, so the next pick can avoid patterns
    istoricLab: [], // the same for the lab (kept apart, so the two rooms don't block each other)
    gradina: null,  // garden: { ghivece: [9 × null | { id, plantat, zile: [days watered], udat }], ierbar: { id: days } }
    cumparate: {},  // shop: item id -> when it was bought
    scoase: {},     // bought things Maria took off / put away (still hers, free to put back)
    calendar: null, // date -> what Maria did that day and its sticker (js/zile.js); never reset
    rafturi: null,  // what stands on each shop shelf, place by place (refilled when she walks in)
  };
}

let stare = null;

export function incarca() {
  try {
    const text = localStorage.getItem(CHEIE);
    stare = text ? JSON.parse(text) : stareNoua();
  } catch (e) {
    console.warn("Salvarea nu a putut fi citită, pornim de la zero.", e);
    stare = stareNoua();
  }
  stare = { ...stareNoua(), ...stare };
  return stare;
}

export function salveaza() {
  try {
    localStorage.setItem(CHEIE, JSON.stringify(stare));
  } catch (e) {
    console.warn("Nu am putut salva.", e);
  }
}

export function s() {
  return stare;
}

// Ask the browser to keep our data even when the iPad is short on space.
export async function cerePastrare() {
  try {
    if (navigator.storage && navigator.storage.persist) await navigator.storage.persist();
  } catch (e) { /* not supported: fine */ }
}

// For testing: in the browser console, run  localStorage.clear()  and reload.
