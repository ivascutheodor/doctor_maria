// Grădina — the winter greenhouse: 9 pots, 25 flowers and a little Christmas tree.
//
// Flowers are decoration only: they never give hints (Muffy does that in the clinic).
//
// How a flower grows. Real time, not game time: every calendar day on which Maria
// waters a flower counts as one day of growth (10%). After watering, the flower is
// happy for 6 hours; then it gets thirsty and can be watered again. It never dies:
// if she forgets, it just waits. On its 10th watered day it is fully grown.
//
// Nothing here runs in a loop. The state is a few timestamps, and the picture is
// redrawn from them whenever Maria looks (opening the garden, tapping a pot) plus
// once a minute while the garden is open, so the timers count down.

import { s, salveaza } from "./stare.js";
import { el, $, asteapta, ICOANE, actualizeazaContoare } from "./ui.js";
import { alege } from "./aleator.js";
import { ascunde, anim, USOR, calm, IESIRE_BULA } from "./miscare.js";

export const UDARE_MS = 6 * 60 * 60 * 1000;      // a watering lasts 6 hours
export const ZILE_MATURA = 10;                     // fully grown on the 10th watered day
const CULORI_GHIVECE = ["terra", "pink", "cream", "terra", "mint", "terra", "cream", "terra", "pink"];
// pot centres in room units (the same 3x3 grid as concept/tools/garden_shop.py)
const C3 = [2.4, 4.6, 6.8];

let date = null;            // assets/gradina.json: plant drawings, pots, names, prices
let ajutor = null;          // helpers lent by main.js
let svgIncarcat = false;
let ceas = null;            // the once-a-minute timer while the garden is open
let bulaTimer = null;
let deschisAproape = null;  // the pot index shown in the close-up, or null

// For testing on a computer: gradinaAvans(7) in the console moves the garden's clock
// 7 hours ahead (the flowers get thirsty), gradinaAvans(24 * 3) three days ahead.
let decalaj = Number(sessionStorage.getItem("gradina-decalaj")) || 0;
const acum = () => Date.now() + decalaj;
window.gradinaAvans = (ore) => {
  decalaj += ore * 3600 * 1000;
  sessionStorage.setItem("gradina-decalaj", decalaj);
  if (!$("#gradina").hidden) deseneazaGhivece();
  return `Ceasul grădinii: +${Math.round(decalaj / 36e5)} ore`;
};
const ziua = (t) => new Date(t).toLocaleDateString("en-CA");   // "2026-12-21", in the iPad's own time zone

export async function incarcaDate() {
  if (!date) date = await fetch("assets/gradina.json").then((r) => r.json());
  return date;
}
export const dateGradina = () => date;

export function initGradina(helpers) {
  ajutor = helpers;
}

// ---------- the garden's state ----------
function gradina() {
  const st = s();
  if (!st.gradina) {
    // first visit: the little Christmas tree is already planted, a gift waiting for her
    st.gradina = { ghivece: Array(9).fill(null), ierbar: {} };
    st.gradina.ghivece[0] = { id: "brad", plantat: acum(), zile: [], udat: null };
    salveaza();
  }
  return st.gradina;
}

export const zile = (g) => Math.min(ZILE_MATURA, g.zile.length);
export const insetata = (g) => !g.udat || acum() - g.udat >= UDARE_MS;
export function etapa(g) {
  const z = zile(g);
  return z === 0 ? "pamant" : z <= 3 ? "rasad" : z <= 6 ? "boboc" : "floare";
}
const ramas = (g) => Math.max(0, UDARE_MS - (acum() - g.udat));
function textTimp(ms) {
  const min = Math.ceil(ms / 60000);
  const h = Math.floor(min / 60), m = min % 60;
  return h ? `${h}h ${String(m).padStart(2, "0")}m` : `${m}m`;
}
export const nume = (id) => date.plante[id]?.nume || id;
export const pretFloare = (id) => date.plante[id].pret;
export const ghivecePline = () => gradina().ghivece.every(Boolean);
export const flori = () => gradina().ghivece;

// The plant drawing for a pot, in the pot's own coordinates (soil centre = 0, 0).
function desenPlanta(g, mare = false) {
  if (!g) return "";
  const e = etapa(g);
  if (e === "pamant") return "";
  if (e === "rasad") return insetata(g) && !mare ? date.rasad_insetat : date.rasad;
  const p = date.plante[g.id];
  if (e === "boboc") return p.boboc;
  // in bloom it still grows a little each day until day 10
  const k = 0.85 + 0.05 * (zile(g) - 7);
  return `<g transform="scale(${k})">${p.floare}</g>`;
}

// ---------- the scene ----------
function spune(text, ms = 4200) {
  const b = $("#bula-gradina");
  const nou = b.cloneNode(false);
  nou.hidden = false;
  nou.append(el("p", {}, text));
  b.replaceWith(nou);
  clearTimeout(bulaTimer);
  if (ms) bulaTimer = setTimeout(() => ascunde(nou, IESIRE_BULA), ms);
}

// Where a point of the room lands, in % of the 1200 × 945 picture
// (the same isometric formula as the drawing scripts).
export function inPoza(x, y, z = 0) {
  const sx = 600 + (x - y) * 48, sy = 560 + (x + y) * 24 - z * 54;
  return { left: sx / 12, top: (sy - 140) / 9.45 };
}

const BUTOANE = [
  { id: "clinica", text: "Clinica", parte: "stanga", actiune: () => iesi() },
  { id: "flori", text: "Flori", parte: "dreapta", actiune: () => catalog() },
  { id: "ierbar", text: "Ierbar", parte: "dreapta", actiune: () => ierbar() },
];

export async function deschideGradina() {
  await incarcaDate();
  const sec = $("#gradina");
  if (!svgIncarcat) {
    $("#camera-gradina").innerHTML = await fetch("assets/gradina.svg").then((r) => r.text());
    svgIncarcat = true;
    for (const parte of ["stanga", "dreapta"]) {
      const nav = $(`#gradina-${parte}`);
      BUTOANE.filter((b) => b.parte === parte).forEach((b, i) => {
        const btn = el("button", { class: "buton-rotund", id: `bg-${b.id}` }, el("span", { class: "cerc", html: ICOANE[b.id] }), b.text);
        btn.style.animationDelay = `${0.2 + i * 0.12}s`;
        btn.addEventListener("click", b.actiune);
        nav.append(btn);
      });
    }
    $("#muffy-gradina").addEventListener("click", () => {
      const m = $("#muffy-gradina");
      m.classList.remove("miau"); void m.offsetWidth; m.classList.add("miau");
      const sete = gradina().ghivece.filter((g) => g && insetata(g)).length;
      spune(sete ? `${sete === 1 ? "O floare e însetată" : `${sete} flori sunt însetate`}. Atinge ghiveciul și udă-l! 💧`
        : alege(["Miau! Aici miroase a primăvară. 🌷", "Am udat și eu... puțin. Mai mult m-am udat pe mine. 🐾",
          "Florile nu-ți dau indicii, doar zâmbete. Indiciile ți le dau eu!", "Când crește o floare de tot, e cea mai frumoasă zi."], Math.random), 3200);
    });
  }
  deseneazaGhivece(true);
  sec.hidden = false;
  sec.classList.remove("pleaca");
  void sec.offsetWidth;
  sec.classList.add("intra");
  clearInterval(ceas);
  ceas = setInterval(() => deseneazaGhivece(), 30000);
  await asteapta(650);
  const g = gradina().ghivece;
  const sete = g.filter((x) => x && insetata(x)).length;
  const goale = g.filter((x) => !x).length;
  spune(g.every((x) => !x || !zile(x)) && g.filter(Boolean).length <= 1
    ? "Bine ai venit în grădină! Ți-am pus un brăduț. Udă-l, apoi alege flori din „Flori”. 🌲"
    : sete ? `${sete === 1 ? "O floare te așteaptă" : `${sete} flori te așteaptă`} să le uzi. 💧`
      : goale ? `Mai ai ${goale === 1 ? "un ghiveci liber" : `${goale} ghivece libere`}. Alege flori din „Flori”!`
        : "Toate florile sunt udate. Ce frumos e aici! 🌸", 5500);
}

async function iesi() {
  clearInterval(ceas);
  const sec = $("#gradina");
  sec.classList.remove("intra");
  sec.classList.add("pleaca");
  await asteapta(450);
  sec.hidden = true;
  sec.classList.remove("pleaca");
  ajutor.laIesire?.();
}

// The 9 pots: each is a button with the pot and the plant drawn in one small SVG.
// Only the pots whose picture changed are rebuilt, so the timers can update often.
function deseneazaGhivece(tot = false) {
  const strat = $("#ghivece");
  if (tot) strat.replaceChildren();
  gradina().ghivece.forEach((g, i) => {
    const ix = i % 3, iy = Math.floor(i / 3);
    const cheie = g ? `${g.id}|${etapa(g)}|${zile(g)}|${insetata(g)}` : "gol";
    let b = strat.children[i];
    if (!b) {
      b = el("button", { class: "ghiveci" });
      const p = inPoza(C3[ix], C3[iy], 0.94);
      b.style.left = `${p.left}%`;
      b.style.top = `${p.top}%`;
      b.style.zIndex = 10 + ix + iy;                       // nearer pots cover farther ones
      b.style.setProperty("--i", i);
      b.addEventListener("click", () => atingeGhiveci(i));
      strat.append(b);
    }
    if (b.dataset.cheie !== cheie) {
      b.dataset.cheie = cheie;
      const uscat = g && insetata(g) && zile(g) > 0;
      b.setAttribute("aria-label", g ? `${nume(g.id)}, ziua ${zile(g)} din 10` : "Ghiveci liber");
      b.innerHTML = `<svg viewBox="-75 -200 150 260">${date.ghivece[CULORI_GHIVECE[i]]}` +
        `${uscat ? date.pamant_uscat : date.pamant}<g transform="scale(1.3)">${desenPlanta(g)}</g></svg>`;
      const sus = !g ? 44 : { pamant: 44, rasad: 60, boboc: 116, floare: 146 }[etapa(g)];
      b.style.setProperty("--semn", `${((200 - sus) / 260) * 100}%`);
      if (!g) b.append(el("span", { class: "semn plus" }, "+"));
      else if (insetata(g)) b.append(el("span", { class: "semn sete", html: ICOANE.picatura }));
      else b.append(el("span", { class: "semn inel" }));
    }
    const inel = b.querySelector(".inel");
    if (inel && g) inel.replaceChildren(inelUdare(ramas(g) / UDARE_MS, 1));
  });
}

// The draining ring: full right after watering, empty when the flower is thirsty again.
// It's an SVG circle whose outline is a dash as long as the part of the time that's left.
function inelUdare(frac, k = 1) {
  const r = 20, C = 2 * Math.PI * r;
  const svg = `<svg viewBox="-30 -30 60 60"><circle r="${r}" fill="#fff" stroke="#e3eef6" stroke-width="7"/>` +
    `<circle r="${r}" fill="none" stroke="#5fb3e8" stroke-width="7" stroke-linecap="round" stroke-dasharray="${(C * frac).toFixed(1)} ${C.toFixed(1)}" transform="rotate(-90)"/>` +
    `<g transform="scale(${0.62 * k})">${ICOANE.picatura_g}</g></svg>`;
  return el("span", { class: "rotita", html: svg });
}

function atingeGhiveci(i) {
  const g = gradina().ghivece[i];
  if (!g) return catalog(i);
  deschideAproape(i);
}

// ---------- close-up: tapping a pot zooms onto it ----------
//
// The zoom is a "FLIP" animation (First, Last, Invert, Play):
//   First:  measure where the small pot is on screen;
//   Last:   put the big pot where it ends up and measure it too;
//   Invert: move and shrink the big pot (transform) so it sits exactly over the small one;
//   Play:   animate the transform back to nothing.
// The big pot seems to fly out of the garden, but the browser only animates a transform.
async function deschideAproape(i, deLa = null) {
  deschisAproape = i;
  const g = gradina().ghivece[i];
  const ap = $("#aproape");
  const vechi = ap.hidden;
  const sursa = deLa || $("#ghivece").children[i].querySelector("svg").getBoundingClientRect();
  ap.replaceChildren(
    el("img", { class: "fundal", src: "assets/gradina_aproape.svg", alt: "" }),
    el("div", { class: "cutie" },
      el("div", { class: "ghiveci-mare", html: ghiveciMare(i, g) }),
      fisaFloare(i, g)),
    el("nav", { class: "butoane", id: "aproape-stanga" },
      el("button", { class: "buton-rotund", onclick: inchideAproape },
        el("span", { class: "cerc", html: ICOANE.inapoi }), "Grădina")));
  ap.hidden = false;
  if (!vechi) return;
  const mare = ap.querySelector(".ghiveci-mare");
  const fin = mare.getBoundingClientRect();
  // the small pot's svg box and the big one's are both "soil in the same relative place", near enough
  const sc = sursa.height / fin.height;
  const dx = sursa.left + sursa.width / 2 - (fin.left + fin.width / 2);
  const dy = sursa.top + sursa.height * 0.77 - (fin.top + fin.height * 0.58);
  anim(ap.querySelector(".fundal"), [{ opacity: 0 }, { opacity: 1 }], 380, "ease");
  anim(mare, [{ transform: `translate(${dx}px, ${dy}px) scale(${sc})`, opacity: 0.4 }, { transform: "none", opacity: 1 }], 520, USOR.intrare);
  anim(ap.querySelector(".fisa-floare"), [{ transform: "translateX(3rem)", opacity: 0 }, { transform: "none", opacity: 1 }], 480, USOR.intrare);
  anim($("#scena-gradina"), [{ transform: "translate(-50%, -50%) scale(1)" }, { transform: "translate(-50%, -50%) scale(1.12)" }], 520, USOR.intrare);
}

async function inchideAproape() {
  const ap = $("#aproape");
  if (ap.hidden) return;
  const i = deschisAproape;
  deschisAproape = null;
  deseneazaGhivece();
  const mare = ap.querySelector(".ghiveci-mare");
  const tinta = $("#ghivece").children[i]?.querySelector("svg").getBoundingClientRect();
  const fin = mare.getBoundingClientRect();
  anim($("#scena-gradina"), [{ transform: "translate(-50%, -50%) scale(1.12)" }, { transform: "translate(-50%, -50%) scale(1)" }], 460, USOR.intrare);
  if (tinta && !calm()) {
    const sc = tinta.height / fin.height;
    const dx = tinta.left + tinta.width / 2 - (fin.left + fin.width / 2);
    const dy = tinta.top + tinta.height * 0.77 - (fin.top + fin.height * 0.58);
    anim(mare, [{ transform: "none", opacity: 1 }, { transform: `translate(${dx}px, ${dy}px) scale(${sc})`, opacity: 0 }], 420, USOR.iesire);
  }
  anim(ap.querySelector(".fisa-floare"), [{ opacity: 1 }, { opacity: 0, transform: "translateX(3rem)" }], 260, USOR.iesire);
  await ascunde(ap, [{ opacity: 1 }, { opacity: 0 }], 420);
}

const subtiaza = (svg) => svg.replace(/stroke-width="([\d.]+)"/g, (m, v) => `stroke-width="${(+v < 2 ? +v * 0.45 : +v).toFixed(2)}"`);

function ghiveciMare(i, g) {
  const ud = g && !insetata(g);
  const planta = subtiaza(desenPlanta(g, true));
  const n = esc(nume(g.id));
  return `<svg viewBox="-230 -420 460 720">${date.ghivece_mari[CULORI_GHIVECE[i]]}` +
    (ud ? '<ellipse cx="10" cy="0" rx="90" ry="11" fill="#3e2c21" opacity="0.6"/>' : "") +
    `<g class="planta-mare" transform="scale(4.6)">${planta}</g>` +
    `<g transform="translate(124,-120) rotate(-6)"><path d="M-4,130 L0,20" stroke="#b8794e" stroke-width="7" stroke-linecap="round"/>` +
    `<rect x="${-14 - n.length * 6}" y="-22" width="${28 + n.length * 12}" height="44" rx="8" fill="#e3c08f" stroke="#b8794e" stroke-width="3"/>` +
    `<text y="7" text-anchor="middle" font-size="19" font-weight="900" fill="#7a5236" font-family="Nunito, sans-serif">${n}</text></g></svg>`;
}
const esc = (t) => String(t).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

function fisaFloare(i, g) {
  const z = zile(g), sete = insetata(g);
  const frunze = el("div", { class: "frunze" });
  for (let k = 0; k < ZILE_MATURA; k++) frunze.append(el("i", { class: k < z ? "plina" : "" }));
  const ud = el("button", { class: `buton udare${sete ? "" : " asteapta"}`, onclick: () => uda(i) },
    el("span", { html: ICOANE.picatura }), sete ? "Udă" : "Udă (mai târziu)");
  const fisa = el("div", { class: "fisa-floare" },
    el("h2", {}, nume(g.id)),
    el("p", { class: "despre" }, `„${date.plante[g.id].despre}”`),
    el("b", { class: "zi" }, z >= ZILE_MATURA ? "A crescut de tot! 🌸" : z === 0 ? "Udă-o ca să încolțească" : `Crește: ziua ${z} din ${ZILE_MATURA}`),
    frunze,
    el("p", { class: "mic" }, z >= ZILE_MATURA ? "E cea mai frumoasă floare din grădină."
      : `Fiecare zi în care o uzi o face să crească. ${ZILE_MATURA - z === 1 ? "Mai are o zi." : `Mai are ${ZILE_MATURA - z} zile.`}`),
    el("div", { class: "timp" },
      sete ? el("span", { class: "rotita sete", html: `<svg viewBox="-30 -30 60 60"><circle r="20" fill="#fff" stroke="#e3eef6" stroke-width="7"/><g transform="scale(0.8)">${ICOANE.picatura_g}</g></svg>` })
        : inelUdare(ramas(g) / UDARE_MS, 1.4),
      el("div", {},
        el("b", {}, sete ? "Însetată!" : textTimp(ramas(g))),
        el("small", {}, sete ? "Poți s-o uzi acum." : "până trebuie udată din nou"))),
    ud,
    el("button", { class: "buton scoate", onclick: () => scoate(i) }, el("span", { html: ICOANE.lopatica }), "Scoate floarea"),
    el("p", { class: "mic centru" }, "(face loc pentru alta, o păstrezi în Ierbar)"));
  return fisa;
}

async function uda(i) {
  const g = gradina().ghivece[i];
  if (!insetata(g)) {
    toastFisa(`E încă udată. Revino peste ${textTimp(ramas(g))}. 💧`);
    return;
  }
  const t = acum();
  const zi = ziua(t);
  const nouaZi = !g.zile.includes(zi);
  const inainte = etapa(g);
  g.udat = t;
  if (nouaZi) g.zile.push(zi);
  salveaza();
  // water drops fall on the plant (only transform + opacity move)
  const mare = $("#aproape .ghiveci-mare");
  if (mare && !calm()) {
    for (let k = 0; k < 9; k++) {
      const d = el("i", { class: "strop" });
      d.style.left = `${38 + Math.random() * 30}%`;
      d.style.top = `${18 + Math.random() * 10}%`;
      mare.append(d);
      d.animate([{ transform: "translateY(0)", opacity: 0 }, { opacity: 1, offset: 0.2 }, { transform: "translateY(14rem)", opacity: 0 }],
        { duration: 700, delay: k * 70, easing: "cubic-bezier(.5,0,1,.6)" }).finished.then(() => d.remove(), () => d.remove());
    }
    await asteapta(500);
  }
  deschideAproape(i);       // redraw the close-up with the new state
  const dupa = etapa(g);
  if (dupa !== inainte) {
    const mesaj = { rasad: "A încolțit! 🌱", boboc: "A făcut boboc!", floare: "A înflorit! 🌸" }[dupa];
    if (mesaj) toastFisa(mesaj);
    anim($("#aproape .planta-mare"), [{ transform: "scale(4.1)" }, { transform: "scale(4.9)" }, { transform: "scale(4.6)" }], 700, USOR.arc);
  } else toastFisa(zile(g) >= ZILE_MATURA ? "Mulțumesc! 💧" : nouaZi ? `Udată! Încă o zi de creștere: ${zile(g)} din ${ZILE_MATURA}.` : "Udată! Azi a crescut deja, mâine mai crește. 💧");
}

function toastFisa(text) {
  const f = $("#aproape .fisa-floare");
  if (!f) return;
  f.querySelector(".mesaj")?.remove();
  const m = el("div", { class: "mesaj" }, text);
  f.append(m);
  setTimeout(() => ascunde(m, [{ opacity: 1 }, { opacity: 0 }], 300).then(() => m.remove()), 3200);
}

function scoate(i) {
  const g = gradina().ghivece[i];
  const f = $("#aproape .fisa-floare");
  f.querySelector(".confirma")?.remove();
  f.append(el("div", { class: "confirma" },
    el("p", {}, `Scoți ${nume(g.id).toLowerCase()} din ghiveci? O presezi în Ierbar și o poți replanta oricând, gratis, cu tot cu zilele ei.`),
    el("div", { class: "rand" },
      el("button", { class: "buton", onclick: async () => {
        scoateDinGhiveci(i);
        await inchideAproape();
        deseneazaGhivece();
        spune("Am pus-o în Ierbar, între pagini. Acum ai un ghiveci liber! 📖", 4500);
      } }, "Da, scoate-o"),
      el("button", { class: "buton secundar", onclick: (e) => e.target.closest(".confirma").remove() }, "Nu"))));
}

function scoateDinGhiveci(i) {
  const gr = gradina();
  const g = gr.ghivece[i];
  if (!g) return;
  gr.ierbar[g.id] = Math.max(gr.ierbar[g.id] || 0, zile(g));
  gr.ghivece[i] = null;
  salveaza();
}

// ---------- planting ----------
const arePret = (p) => (p.banuti ? s().banuti >= p.banuti : s().inimioare >= p.inimioare);
const textPret = (p) => (p.banuti ? `${p.banuti} bănuți` : `${p.inimioare} ${p.inimioare === 1 ? "inimioară" : "inimioare"}`);
function eticheta(p, cls = "") {
  return el("span", { class: `pret ${cls}`, html: (p.banuti ? ICOANE.banut : ICOANE.inimioara) + `<b>${p.banuti || p.inimioare}</b>` });
}
function plateste(p) {
  if (p.banuti) s().banuti -= p.banuti; else s().inimioare -= p.inimioare;
  actualizeazaContoare(true);
}

// The catalogue of flowers. slot = the empty pot she tapped (or null: the first free one).
export async function catalog(slot = null) {
  await incarcaDate();
  const gr = gradina();
  const libere = gr.ghivece.filter((x) => !x).length;
  const carduri = date.ordine.map((id, k) => {
    const p = date.plante[id];
    const inGradina = gr.ghivece.filter((g) => g?.id === id).length;
    const dinIerbar = gr.ierbar[id] != null;
    const poate = dinIerbar || arePret(p.pret);
    const card = el("button", { class: `card-floare${poate ? "" : " pal"}${p.pret.inimioare ? " rara" : ""}`, onclick: () => alegeFloare(id, slot) },
      el("span", { class: "desen", html: `<svg viewBox="-55 -128 110 134"><g transform="scale(0.95)">${p.floare}</g></svg>` }),
      el("b", {}, p.nume),
      dinIerbar ? el("span", { class: "pret gratis" }, "din Ierbar · gratis") : eticheta(p.pret),
      inGradina ? el("span", { class: "in-gradina" }, inGradina > 1 ? `în grădină ×${inGradina}` : "în grădină") : null);
    card.style.setProperty("--i", k);
    return card;
  });
  ajutor.panou("Flori de plantat",
    libere ? `Ai ${libere === 1 ? "un ghiveci liber" : `${libere} ghivece libere`}. Alege o floare.`
      : "Grădina e plină: alege o floare, apoi pe cea care îi face loc.",
    el("div", { class: "flori-catalog" }, carduri),
    el("p", { class: "legenda" }, "Florile pale costă mai mult decât ai acum · chenarul roz = se plătesc cu inimioare"));
}

// From the shop or the catalogue: she picked a flower. Plant it, or ask which one leaves.
export async function alegeFloare(id, slot = null) {
  await incarcaDate();
  const gr = gradina();
  const p = date.plante[id];
  const gratis = gr.ierbar[id] != null;
  if (!gratis && !arePret(p.pret)) {
    const lipsa = p.pret.banuti ? `${p.pret.banuti - s().banuti} bănuți` : `${p.pret.inimioare - s().inimioare} inimioare`;
    ajutor.toast(`Mai ai nevoie de ${lipsa} pentru ${p.nume.toLowerCase()}. Hai la clinică! 💪`);
    return;
  }
  if (slot == null) slot = gr.ghivece.findIndex((x) => !x);
  const plin = slot < 0;
  let deScos = null;
  const desen = el("span", { class: "desen mare", html: `<svg viewBox="-55 -128 110 134">${p.floare}</svg>` });
  const mini = plin ? el("div", { class: "mini-gradina" }, gr.ghivece.map((g, k) => {
    const b = el("button", { class: "mini", "aria-label": nume(g.id), html: `<svg viewBox="-60 -150 120 210">${date.ghivece[CULORI_GHIVECE[k]]}${date.pamant}<g transform="scale(1.2)">${desenPlanta(g)}</g></svg>` });
    b.addEventListener("click", () => {
      deScos = k;
      mini.querySelectorAll(".mini").forEach((x) => x.classList.toggle("ales", x === b));
      ok.disabled = false;
      rezumat.textContent = `Scoți: ${nume(g.id)}  →  Plantezi: ${p.nume}`;
    });
    return b;
  })) : null;
  const rezumat = el("p", { class: "rezumat" }, plin ? "Atinge floarea care face loc." : "");
  const ok = el("button", { class: "buton", disabled: plin, onclick: () => {
    if (plin) scoateDinGhiveci(deScos);
    planteaza(id, plin ? deScos : slot, !gratis);
  } }, plin ? "Schimbă" : gratis ? "Replantează" : `Plantează · ${textPret(p.pret)}`);
  ajutor.panou(plin ? "Grădina e plină!" : p.nume,
    plin ? `Alege ce floare scoți ca să faci loc pentru ${p.nume.toLowerCase()}. Cea scoasă nu se pierde: o presezi în Ierbar și o poți replanta oricând, gratis.`
      : `„${p.despre}”`,
    el("div", { class: "alege-floare" },
      el("div", { class: "stanga" }, desen, el("b", {}, p.nume), gratis ? el("span", { class: "pret gratis" }, `din Ierbar · ${gr.ierbar[id]} zile`) : eticheta(p.pret)),
      el("div", { class: "dreapta" }, mini, rezumat,
        el("div", { class: "rand" }, ok, el("button", { class: "buton secundar", onclick: () => catalog(null) }, "Înapoi la flori")))));
}

async function planteaza(id, slot, plata) {
  const gr = gradina();
  const p = date.plante[id];
  const zileVechi = gr.ierbar[id];
  if (plata) plateste(p.pret);
  gr.ghivece[slot] = { id, plantat: acum(), zile: zileVechi ? Array(zileVechi).fill("ierbar") : [], udat: null };
  if (zileVechi != null) delete gr.ierbar[id];
  salveaza();
  ajutor.inchidePanou();
  const inGradina = !$("#gradina").hidden;
  if (!inGradina) {
    ajutor.toast(`Am plantat ${p.nume.toLowerCase()} în Grădină! Nu uita s-o uzi. 🌱`, 4000);
    return;
  }
  deseneazaGhivece();
  const b = $("#ghivece").children[slot];
  b.classList.remove("plantat"); void b.offsetWidth; b.classList.add("plantat");
  spune(`Am plantat ${p.nume.toLowerCase()}! Acum atinge ghiveciul și udă-l, ca să încolțească. 💧`, 5000);
}

// ---------- the Ierbar: pressed flowers that left the garden ----------
function ierbar() {
  const gr = gradina();
  const ids = Object.keys(gr.ierbar);
  ajutor.panou("Ierbarul meu",
    "Florile scoase din grădină stau aici, presate între pagini. Le poți replanta oricând, gratis, cu tot cu zilele lor.",
    ids.length
      ? el("div", { class: "flori-catalog ierbar" }, ids.map((id, k) => {
        const c = el("button", { class: "card-floare presata", onclick: () => alegeFloare(id) },
          el("span", { class: "desen", html: `<svg viewBox="-55 -128 110 134"><g transform="scale(0.95)">${date.plante[id].floare}</g></svg>` }),
          el("b", {}, nume(id)),
          el("span", { class: "pret gratis" }, `${gr.ierbar[id]} ${gr.ierbar[id] === 1 ? "zi" : "zile"} · replantează`));
        c.style.setProperty("--i", k);
        return c;
      }))
      : el("div", { class: "gol" }, el("p", {}, "Încă nicio floare presată. Când scoți o floare din ghiveci, ajunge aici. 📖")));
}
