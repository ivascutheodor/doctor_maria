// Decor — what Maria bought in the shop shows up in the clinic and on Muffy.
//
// Every bought thing has a SLOT (one rug on the floor, one hat on Muffy's head...).
// In each slot only one thing is out at a time: the one she put there last. The others
// wait in the cupboard ("dulap") and she can swap them for free whenever she likes.
// Two lists in the save make this work: `cumparate` (what she owns, never shrinks) and
// `scoase` (what is put away). What we draw = owned minus put away, one per slot.
//
// Room items are small pictures laid over the clinic, placed with the same isometric
// formula as the room drawing, so a lamp lands exactly on the desk.
// Muffy's accessories are drawn INTO her picture: we take the text of muffy.svg, add
// the shapes, and give the <img> the new picture through a "blob URL" (a picture made
// in memory). Her breathing and hopping animations keep working, because they move
// the <img>, whatever picture it shows.

import { s, salveaza } from "./stare.js";
import { $, el } from "./ui.js";
import { incarcaDate, inPoza } from "./gradina.js";

// slot -> where it goes: x, y, z in clinic room units; k = size; perete = on the left wall (skewed)
const LOCURI = {
  birou: { x: 6.55, y: 0.5, z: 1.59, k: 1.5 },
  covor: { x: 2.3, y: 8.5, z: 0, k: 2.4 },
  tablou: { x: 0.03, y: 8.9, z: 4.2, k: 1.7, perete: true },
  fotoliu: { x: 3.3, y: 9.4, z: 0, k: 2.3 },
  pervaz: { x: 0.2, y: 7.3, z: 2.5, k: 1.25 },
  perna: { x: 3.6, y: 6.4, z: 0, k: 1.7 },
  jucarie: { x: 4.8, y: 3.4, z: 0, k: 1.3 },
  colt: { x: 9.3, y: 3.7, z: 0, k: 2.0 },
};
// Muffy's slots, in the order they are drawn on top of her (a hat goes over the glasses' arms)
const SLOTURI_MUFFY = ["gat", "ochi", "ureche", "cap"];

let date = null;
let muffySvg = null;
let blobVechi = null;

const scoase = () => (s().scoase ||= {});
export const pusDeoparte = (cheie) => !!s().scoase?.[cheie];
// Is it out right now (on Muffy / in the clinic)? Only one thing per slot is.
export const esteAfara = (cheie) => !!date?.obiecte[cheie] && inSlot(date.obiecte[cheie].slot) === cheie;

// The thing out in a slot: owned, not put away; if (from an older save) several are out, the newest.
function inSlot(slot) {
  const cump = s().cumparate || {};
  let ales = null;
  for (const [cheie, cand] of Object.entries(cump)) {
    const o = date.obiecte[cheie];
    if (!o || o.slot !== slot || pusDeoparte(cheie)) continue;
    if (!ales || cand > cump[ales]) ales = cheie;
  }
  return ales;
}

// Puts a thing out (on Muffy / in the clinic). Whatever was in its slot goes to the cupboard.
// Returns the names of the things that were put away, for Muffy to mention.
export function puneLucru(cheie) {
  const o = date.obiecte[cheie];
  delete scoase()[cheie];
  const mutate = [];
  if (o.slot) {
    for (const alta of Object.keys(s().cumparate || {})) {
      if (alta !== cheie && date.obiecte[alta]?.slot === o.slot && !pusDeoparte(alta)) {
        scoase()[alta] = true;
        mutate.push(date.obiecte[alta].nume);
      }
    }
  }
  salveaza();
  return mutate;
}

export function scoateLucru(cheie) {
  scoase()[cheie] = true;
  salveaza();
}

export async function aplicaDecor() {
  date = await incarcaDate();

  // room items
  const strat = $("#decor");
  strat.replaceChildren();
  for (const [slot, loc] of Object.entries(LOCURI)) {
    const id = inSlot(slot);
    if (!id) continue;
    const k = loc.k * (date.obiecte[id].k || 1);
    const p = inPoza(loc.x, loc.y, loc.z);
    const d = el("div", { class: `decor${loc.perete ? " pe-perete" : ""}`, html: `<svg viewBox="-35 -55 70 57">${date.obiecte[id].svg}</svg>` });
    d.style.left = `${p.left}%`;
    d.style.top = `${p.top}%`;
    d.style.width = `${(70 * k) / 12}%`;
    d.style.height = `${(57 * k) / 9.45}%`;
    d.style.zIndex = Math.round((loc.x + loc.y) * 10);
    strat.append(d);
  }

  // Muffy's accessories
  const purtate = [...SLOTURI_MUFFY, "spate"].map(inSlot).filter(Boolean);
  const img = $("#muffy");
  if (!purtate.length) {
    if (blobVechi) { img.src = "assets/muffy.svg"; URL.revokeObjectURL(blobVechi); blobVechi = null; }
    return;
  }
  if (!muffySvg) muffySvg = await fetch("assets/muffy.svg").then((r) => r.text());
  const a = date.accesorii;
  const spate = inSlot("spate");
  const pe = SLOTURI_MUFFY.map(inSlot).filter(Boolean);
  let svg = muffySvg;
  if (spate && a[spate].spate) svg = svg.replace("<!-- BODY -->", `${a[spate].spate}<!-- BODY -->`);
  const sus = (spate ? a[spate].fata || "" : "") + pe.map((id) => a[id].fata || "").join("");
  svg = svg.replace(/<\/svg>\s*$/, `${sus}</svg>`);
  const url = URL.createObjectURL(new Blob([svg], { type: "image/svg+xml" }));
  img.src = url;
  if (blobVechi) URL.revokeObjectURL(blobVechi);
  blobVechi = url;
}
