// Decor — what Maria bought in the shop shows up in the clinic.
//
// Room items are small pictures laid over the clinic, placed with the same isometric
// formula as the room drawing, so a lamp lands exactly on the desk.
// Muffy's accessories are drawn INTO her picture: we take the text of muffy.svg, add
// the bow / cape / crown shapes, and give the <img> the new picture through a "blob
// URL" (a picture made in memory). Her breathing and hopping animations keep working,
// because they move the <img>, whatever picture it shows.

import { s } from "./stare.js";
import { $, el } from "./ui.js";
import { incarcaDate, inPoza } from "./gradina.js";

// x, y, z in clinic room units; k = size; perete = glued to the left wall (skewed)
const LOCURI = {
  lampa: { x: 6.55, y: 0.5, z: 1.59, k: 1.5 },
  covor: { x: 2.3, y: 8.5, z: 0, k: 2.4 },
  tablou: { x: 0.03, y: 8.9, z: 4.2, k: 1.7, perete: true },
  fotoliu: { x: 3.3, y: 9.4, z: 0, k: 2.3 },
  glob: { x: 0.2, y: 7.3, z: 2.5, k: 1.25 },
  perna: { x: 3.6, y: 6.4, z: 0, k: 1.7 },
  jucarie: { x: 4.8, y: 3.4, z: 0, k: 1.3 },
};

let muffySvg = null;
let blobVechi = null;

export async function aplicaDecor() {
  const date = await incarcaDate();
  // "avem" = bought AND not put away: only these are shown
  const scoase = s().scoase || {};
  const avem = Object.fromEntries(Object.entries(s().cumparate || {}).filter(([id]) => !scoase[id]));

  // room items
  const strat = $("#decor");
  strat.replaceChildren();
  for (const [id, loc] of Object.entries(LOCURI)) {
    if (!avem[id]) continue;
    const p = inPoza(loc.x, loc.y, loc.z);
    const d = el("div", { class: `decor${loc.perete ? " pe-perete" : ""}`, html: `<svg viewBox="-35 -55 70 57">${date.obiecte[id].svg}</svg>` });
    d.style.left = `${p.left}%`;
    d.style.top = `${p.top}%`;
    d.style.width = `${(70 * loc.k) / 12}%`;
    d.style.height = `${(57 * loc.k) / 9.45}%`;
    d.style.zIndex = Math.round((loc.x + loc.y) * 10);
    strat.append(d);
  }

  // Muffy's accessories
  const purtate = ["pelerina", "fundita", "coronita"].filter((id) => avem[id]);
  const img = $("#muffy");
  if (!purtate.length) {
    if (blobVechi) { img.src = "assets/muffy.svg"; URL.revokeObjectURL(blobVechi); blobVechi = null; }
    return;
  }
  if (!muffySvg) muffySvg = await fetch("assets/muffy.svg").then((r) => r.text());
  let svg = muffySvg;
  const a = date.accesorii;
  if (avem.pelerina) svg = svg.replace("<!-- BODY -->", `${a.pelerina_spate}<!-- BODY -->`);
  const sus = (avem.pelerina ? a.pelerina_fata : "") + (avem.fundita ? a.fundita : "") + (avem.coronita ? a.coronita : "");
  svg = svg.replace(/<\/svg>\s*$/, `${sus}</svg>`);
  const url = URL.createObjectURL(new Blob([svg], { type: "image/svg+xml" }));
  img.src = url;
  if (blobVechi) URL.revokeObjectURL(blobVechi);
  blobVechi = url;
}
