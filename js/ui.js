// Small helpers for building the screen, and the icons.

// el("div", {class: "x"}, "text", child...) makes an element.
// Text always goes in with textContent, never as HTML, so a stray "<" in a case
// can never break the page.
export function el(tag, attrs = {}, ...copii) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v == null || v === false) continue;
    if (k === "class") e.className = v;
    else if (k === "html") e.innerHTML = v;           // only for our own SVG icons
    else if (k.startsWith("on")) e.addEventListener(k.slice(2), v);
    else e.setAttribute(k, v === true ? "" : v);
  }
  for (const c of copii.flat()) {
    if (c == null || c === false) continue;
    e.append(c instanceof Node ? c : document.createTextNode(String(c)));
  }
  return e;
}

export const $ = (sel) => document.querySelector(sel);
export const asteapta = (ms) => new Promise((r) => setTimeout(r, ms));

const S = (body) => `<svg viewBox="0 0 48 48" fill="none" stroke-linecap="round" stroke-linejoin="round">${body}</svg>`;

export const ICOANE = {
  sala: S(`<path d="M10 22h28v8H10z" fill="#8fd0c0" stroke="#4a9f8e" stroke-width="2.5"/><path d="M12 22V12a4 4 0 0 1 4-4h16a4 4 0 0 1 4 4v10" fill="#bfe6dc" stroke="#4a9f8e" stroke-width="2.5"/><path d="M14 30v8M34 30v8" stroke="#4a9f8e" stroke-width="3"/>`),
  jurnal: S(`<path d="M12 8h22a4 4 0 0 1 4 4v28H16a4 4 0 0 1-4-4z" fill="#ee9fac" stroke="#c96f80" stroke-width="2.5"/><path d="M12 36a4 4 0 0 1 4-4h22" stroke="#c96f80" stroke-width="2.5"/><path d="M25 16c-2-3-7-1-5 3l5 5 5-5c2-4-3-6-5-3z" fill="#fff" stroke="none"/>`),
  laborator: S(`<path d="M19 8h10M21 8v12L11 36a3 3 0 0 0 2.6 4.5h20.8A3 3 0 0 0 37 36L27 20V8" fill="#e7e6fb" stroke="#7a74c4" stroke-width="2.5"/><path d="M15 31h18l3 6H12z" fill="#a9a3ee" stroke="none"/><circle cx="22" cy="34" r="1.6" fill="#fff"/><circle cx="27" cy="36" r="1.2" fill="#fff"/>`),
  gradina: S(`<path d="M24 40V22" stroke="#4f9a63" stroke-width="3"/><path d="M24 24c-8 0-12-6-12-12 8 0 12 5 12 12zM24 28c7 0 11-5 11-10-7 0-11 4-11 10z" fill="#a8d8a0" stroke="#4f9a63" stroke-width="2.5"/><path d="M14 40h20" stroke="#a87a4f" stroke-width="3"/>`),
  magazin: S(`<path d="M8 18l4-9h24l4 9" fill="#f7d9c9" stroke="#c98d6c" stroke-width="2.5"/><path d="M8 18c0 3 2.5 5 5.3 5s5.4-2 5.4-5c0 3 2.5 5 5.3 5s5.3-2 5.3-5c0 3 2.6 5 5.4 5S40 21 40 18" fill="#ee9fac" stroke="#c96f80" stroke-width="2.5"/><path d="M11 23v16h26V23" fill="#fff8ee" stroke="#c98d6c" stroke-width="2.5"/><path d="M20 39v-9h8v9" fill="#f6c859" stroke="#c99a35" stroke-width="2.5"/>`),
  calendar: S(`<rect x="8" y="11" width="32" height="29" rx="4" fill="#fff8ee" stroke="#c96f80" stroke-width="2.5"/><path d="M8 19h32" stroke="#c96f80" stroke-width="2.5"/><path d="M8 15a4 4 0 0 1 4-4h24a4 4 0 0 1 4 4v4H8z" fill="#ee9fac"/><path d="M16 7v7M32 7v7" stroke="#c96f80" stroke-width="3"/><path d="M24 25l1.8 3.6 4 .6-2.9 2.8.7 4-3.6-1.9-3.6 1.9.7-4-2.9-2.8 4-.6z" fill="#f6c859" stroke="#c99a35" stroke-width="1.5"/>`),
  clinica: S(`<path d="M8 22L24 9l16 13" stroke="#4a9f8e" stroke-width="3"/><path d="M12 20v19h24V20" fill="#fff8ee" stroke="#4a9f8e" stroke-width="2.5"/><path d="M24 36c-6-4-8-7-6-10 1.5-2 4.5-2 6 .5 1.5-2.5 4.5-2.5 6-.5 2 3 0 6-6 10z" fill="#ee6f86"/>`),
  probe: S(`<path d="M12 12h24M14 12v22a4 4 0 0 0 8 0V12M26 12v22a4 4 0 0 0 8 0V12" fill="#fff" stroke="#7a74c4" stroke-width="2.5"/><path d="M14 24h8v10a4 4 0 0 1-8 0z" fill="#ff9fc6"/><path d="M26 20h8v14a4 4 0 0 1-8 0z" fill="#8fd0c0"/><path d="M8 40h32" stroke="#c9a173" stroke-width="3"/>`),
  // garden and shop
  flori: S(`<rect x="13" y="8" width="22" height="32" rx="3" fill="#f6e3b8" stroke="#b8794e" stroke-width="2.5"/><path d="M13 14l3.7-3.7 3.6 3.7 3.7-3.7 3.7 3.7 3.6-3.7 3.7 3.7" stroke="#b8794e" stroke-width="2"/><path d="M24 36V25" stroke="#4f9a63" stroke-width="2.5"/><path d="M24 26c-4 0-6-3-6-6 4 0 6 2 6 6zM24 29c3.5 0 5.5-2.5 5.5-5-3.5 0-5.5 2-5.5 5z" fill="#a8d8a0" stroke="#4f9a63" stroke-width="1.5"/><path d="M20 20c0-5 8-5 8 0-1 3-7 3-8 0z" fill="#ee6f86" stroke="#c94d65" stroke-width="1.5"/>`),
  ierbar: S(`<path d="M8 12c6-3 11-3 16 1 5-4 10-4 16-1v26c-6-3-11-3-16 1-5-4-10-4-16-1z" fill="#fff8ee" stroke="#a87a4f" stroke-width="2.5"/><path d="M24 13v26" stroke="#a87a4f" stroke-width="2"/><path d="M15 32V22" stroke="#7aa36f" stroke-width="2"/><circle cx="15" cy="20" r="3.5" fill="#ee9fac"/><path d="M33 32V21" stroke="#7aa36f" stroke-width="2"/><path d="M33 22l-3-4h6z" fill="#a9a3ee"/>`),
  rafturi: S(`<path d="M10 8h28v32H10z" fill="#c99a6b" stroke="#8a5e3c" stroke-width="2.5"/><path d="M10 19h28M10 30h28" stroke="#8a5e3c" stroke-width="2.5"/><circle cx="17" cy="15" r="3" fill="#ee6f86"/><rect x="24" y="12" width="8" height="6" rx="1" fill="#8fd0c0"/><path d="M15 29l3-6 3 6z" fill="#f6c859"/><circle cx="29" cy="26" r="3" fill="#9cc2ff"/><path d="M14 40v-4h6v4M28 40v-4h6v4" fill="#e39a6c"/>`),
  dulap: S(`<rect x="10" y="7" width="28" height="34" rx="3" fill="#f2b8c3" stroke="#c45a78" stroke-width="2.5"/><path d="M24 7v34" stroke="#c45a78" stroke-width="2.5"/><circle cx="21" cy="24" r="1.8" fill="#c45a78"/><circle cx="27" cy="24" r="1.8" fill="#c45a78"/><path d="M13 41v3M35 41v3" stroke="#c45a78" stroke-width="2.5"/><path d="M15 12l3 3 4-5" stroke="#fff" stroke-width="2"/>`),
  inapoi: S(`<path d="M34 24H14M23 14L13 24l10 10" stroke="#4a7f74" stroke-width="4.5"/>`),
  picatura: `<svg viewBox="-15 -16 30 33"><path d="M0,-14 C6,-5 10,0 10,5 C10,11 5,15 0,15 C-5,15 -10,11 -10,5 C-10,0 -6,-5 0,-14 Z" fill="#5fb3e8" stroke="#3f7da2" stroke-width="1.6"/><ellipse cx="-4" cy="5" rx="2.4" ry="4" fill="#fff" opacity=".7"/></svg>`,
  picatura_g: `<path d="M0,-14 C6,-5 10,0 10,5 C10,11 5,15 0,15 C-5,15 -10,11 -10,5 C-10,0 -6,-5 0,-14 Z" fill="#5fb3e8" stroke="#3f7da2" stroke-width="1.6"/><ellipse cx="-4" cy="5" rx="2.4" ry="4" fill="#fff" opacity=".7"/>`,
  lopatica: `<svg viewBox="-14 -24 28 46"><g transform="rotate(35)"><rect x="-3.5" y="-22" width="7" height="14" rx="3" fill="#b8794e"/><path d="M0,-9 L0,-5" stroke="#8a93a0" stroke-width="3"/><path d="M-9,-5 L9,-5 C9,8 3,16 0,20 C-3,16 -9,8 -9,-5 Z" fill="#cfd6dd" stroke="#8a93a0" stroke-width="1.6"/></g></svg>`,
  banut: `<svg viewBox="0 0 40 40"><circle cx="20" cy="20" r="17" fill="#f6c859" stroke="#c99a35" stroke-width="3"/><circle cx="20" cy="20" r="11" fill="none" stroke="#e0ac3a" stroke-width="2"/></svg>`,
  inimioara: `<svg viewBox="0 0 40 40"><path d="M20,34 C6,24 3,16 6,10 C9,4 17,4 20,11 C23,4 31,4 34,10 C37,16 34,24 20,34Z" fill="#ee6f86" stroke="#c94d65" stroke-width="3" stroke-linejoin="round"/></svg>`,
  lacat: `<svg viewBox="0 0 24 24"><rect x="5" y="10" width="14" height="11" rx="2.5" fill="#fff"/><path d="M8 10V8a4 4 0 0 1 8 0v2" stroke="#fff" stroke-width="2.6" fill="none"/></svg>`,

  // examination tools
  stetoscop: S(`<path d="M14 8v10a8 8 0 0 0 16 0V8" stroke="#ee6f86" stroke-width="3"/><path d="M22 26v6a7 7 0 0 0 14 0v-4" stroke="#ee6f86" stroke-width="3"/><circle cx="36" cy="24" r="4.5" fill="#dfe4ee" stroke="#7d8aa3" stroke-width="2.5"/>`),
  termometru: S(`<path d="M20 30V10a4 4 0 0 1 8 0v20a7 7 0 1 1-8 0z" fill="#fff" stroke="#7d8aa3" stroke-width="2.5"/><circle cx="24" cy="35" r="4" fill="#ee6f86"/><path d="M24 33V17" stroke="#ee6f86" stroke-width="3"/>`),
  intrebare: S(`<path d="M8 12a5 5 0 0 1 5-5h22a5 5 0 0 1 5 5v14a5 5 0 0 1-5 5H20l-8 7v-7h1a5 5 0 0 1-5-5z" fill="#fff8ee" stroke="#c98d6c" stroke-width="2.5"/><path d="M20 15a4 4 0 1 1 5.5 3.7c-1 .5-1.5 1.2-1.5 2.3" stroke="#c98d6c" stroke-width="2.6"/><circle cx="24" cy="25" r="1.5" fill="#c98d6c"/>`),
  lupa: S(`<circle cx="20" cy="20" r="11" fill="#e6f4fb" stroke="#5f8fb3" stroke-width="3"/><path d="M28 28l11 11" stroke="#a87a4f" stroke-width="5"/><path d="M15 16a6 6 0 0 1 5-3" stroke="#fff" stroke-width="2.5"/>`),
  analize: S(`<path d="M18 6h12M20 6v30a4 4 0 0 0 8 0V6" fill="#fff" stroke="#7d8aa3" stroke-width="2.5"/><path d="M20 22h8v14a4 4 0 0 1-8 0z" fill="#ee6f86"/><path d="M10 40h28" stroke="#c9c3d6" stroke-width="2.5"/>`),
  microscop: S(`<path d="M20 8l6 3-7 14-6-3z" fill="#dfe4ee" stroke="#5d6b8a" stroke-width="2.5"/><path d="M14 40h24M30 40a10 10 0 0 0-6-17" stroke="#5d6b8a" stroke-width="3"/><path d="M16 30h12" stroke="#5d6b8a" stroke-width="3"/>`),
  laborator_unealta: S(`<path d="M19 8h10M21 8v12L11 36a3 3 0 0 0 2.6 4.5h20.8A3 3 0 0 0 37 36L27 20V8" fill="#e7e6fb" stroke="#7a74c4" stroke-width="2.5"/><path d="M15 31h18l3 6H12z" fill="#a9a3ee"/>`),
  // lab tools (chemistry samples)
  apa_de_brom: S(`<path d="M18 6h12M20 6v8l-9 22a3 3 0 0 0 2.8 4h20.4a3 3 0 0 0 2.8-4L28 14V6" fill="#fff" stroke="#8a5a3c" stroke-width="2.5"/><path d="M14.5 28h19l3.2 8.5a2 2 0 0 1-1.9 2.5H13.2a2 2 0 0 1-1.9-2.5z" fill="#d9773a"/><circle cx="22" cy="33" r="1.5" fill="#fff" opacity=".7"/>`),
  permanganat: S(`<path d="M17 6h14M19 6v30a5 5 0 0 0 10 0V6" fill="#fff" stroke="#6f4a8f" stroke-width="2.5"/><path d="M19 20h10v16a5 5 0 0 1-10 0z" fill="#a83fa8"/><path d="M10 42h28" stroke="#c9c3d6" stroke-width="2.5"/>`),
  flacara: S(`<path d="M24 6c2 7 10 11 10 20a10 10 0 0 1-20 0c0-5 3-8 4-12 1 4 3 5 4 6 1-5 0-9 2-14z" fill="#9cc2ff" stroke="#3f6fd1" stroke-width="2.5"/><path d="M24 24c1 3 4 5 4 8a4 4 0 0 1-8 0c0-3 3-4 4-8z" fill="#e9f2ff"/><path d="M16 42h16" stroke="#8a93a0" stroke-width="3"/>`),
  reactiv: S(`<path d="M16 8h16M18 8v26a6 6 0 0 0 12 0V8" fill="#fff" stroke="#5f8fb3" stroke-width="2.5"/><path d="M18 22h12v12a6 6 0 0 1-12 0z" fill="#dfe8f2"/><path d="M20 36c2-3 6-3 8 0" fill="#c8b98a" stroke="none"/><circle cx="22" cy="28" r="1.4" fill="#9fb4c9"/><circle cx="26" cy="25" r="1.1" fill="#9fb4c9"/>`),
  cantar: S(`<path d="M8 32h32l-3 8H11z" fill="#e9ecef" stroke="#7d8aa3" stroke-width="2.5"/><rect x="16" y="34" width="16" height="4" rx="1" fill="#1d3b3a"/><path d="M12 28h24" stroke="#7d8aa3" stroke-width="3"/><path d="M19 28l2-12h6l2 12" fill="#e7e6fb" stroke="#7a74c4" stroke-width="2.5"/>`),
  caiet: S(`<rect x="11" y="7" width="26" height="34" rx="3" fill="#fff8ee" stroke="#7a74c4" stroke-width="2.5"/><path d="M11 13h-3M11 21h-3M11 29h-3M11 37h-3" stroke="#7a74c4" stroke-width="2.5"/><path d="M17 16h14M17 22h14M17 28h9" stroke="#a9a3ee" stroke-width="2.5"/>`),
  trusa: S(`<path d="M16 26l16-6M16 26l-4 10M32 20l6 8M32 20l-2-10" stroke="#8a93a0" stroke-width="3"/><circle cx="16" cy="26" r="6" fill="#3d3550"/><circle cx="32" cy="20" r="6" fill="#3d3550"/><circle cx="12" cy="37" r="4" fill="#fff" stroke="#9aa3ad" stroke-width="2"/><circle cx="38" cy="29" r="4" fill="#fff" stroke="#9aa3ad" stroke-width="2"/><circle cx="30" cy="9" r="4" fill="#fff" stroke="#9aa3ad" stroke-width="2"/>`),
  proba: `<svg viewBox="0 0 120 140" fill="none" stroke-linejoin="round" stroke-linecap="round"><ellipse cx="60" cy="128" rx="40" ry="8" fill="#000" opacity=".08"/><path d="M48 12h24M51 12v34L22 112a8 8 0 0 0 7.3 11h61.4a8 8 0 0 0 7.3-11L69 46V12" fill="#f3fbff" stroke="#7d93a6" stroke-width="4"/><path d="M33 88h54l10 24a8 8 0 0 1-7.3 11H29.3a8 8 0 0 1-7.3-11z" fill="var(--lichid, #a9a3ee)"/><path d="M36 96l7-17" stroke="#fff" stroke-width="5" opacity=".6"/><circle cx="56" cy="104" r="4" fill="#fff" opacity=".7"/><circle cx="68" cy="96" r="3" fill="#fff" opacity=".6"/><rect x="40" y="56" width="40" height="22" rx="4" fill="#fffaf0" stroke="#d9b98d" stroke-width="2.5"/><path d="M48 64h24M48 71h14" stroke="#c8b6a0" stroke-width="2.5"/></svg>`,
  document: S(`<path d="M12 6h17l8 8v28H12z" fill="#fff" stroke="#c98d6c" stroke-width="2.5"/><path d="M29 6v8h8M17 22h14M17 28h14M17 34h9" stroke="#c98d6c" stroke-width="2.5"/>`),
};

// what each tool is called on its button
export const UNELTE = {
  stetoscop: "Ascultă cu stetoscopul",
  termometru: "Măsoară temperatura",
  intrebare: "Pune o întrebare",
  lupa: "Privește cu lupa",
  analize: "Trimite la analize",
  microscop: "Privește la microscop",
  laborator: "Testează în laborator",
  apa_de_brom: "Apă de brom",
  permanganat: "Permanganat de potasiu",
  flacara: "Arde la flacără",
  reactiv: "Reactivi de identificare",
  cantar: "Pune pe cântar",
  caiet: "Citește caietul",
  trusa: "Construiește modelul",
};
export const icoanaUnealta = (u) => ICOANE[u === "laborator" ? "laborator_unealta" : u] || ICOANE.lupa;

// ---------- counters at the top right ----------
import { s } from "./stare.js";
import { ascunde, numara, calm } from "./miscare.js";

export function actualizeazaContoare(animat = false) {
  for (const [id, val] of [["c-banuti", s().banuti], ["c-inimioare", s().inimioare]]) {
    const c = document.getElementById(id);
    const span = c.querySelector("span");
    if (span.dataset.val !== String(val)) {
      span.dataset.val = val;                          // the real value; the text may still be counting
      if (animat) {
        numara(span, val);                             // 10 → 20 rolls up instead of jumping
        // remove + re-add the class to replay the bump. Reading offsetWidth in between
        // forces the browser to notice the class was gone ("reflow"), or it would merge both steps.
        c.classList.remove("creste", "primeste"); void c.offsetWidth; c.classList.add("creste");
      } else span.textContent = val;
    }
  }
}

// A reward: "+10" pops up where Maria answered, and a few coins (or hearts) fly in an
// arc to their counter. Resolves when the last one lands.
//
// How to fly in a curve with only transform: two nested elements. The outer one moves
// sideways at an even pace, the inner one moves up/down with a different easing.
// Added together, two straight movements with different speeds make a curved path,
// the same way a thrown ball moves steadily forward while gravity changes its height.
export function zboaraCastig(text, deLa, spre, intarziere = 0) {
  const contor = document.getElementById(spre);
  const tinta = contor.querySelector("svg").getBoundingClientRect();
  const joc = document.getElementById("joc");
  const x = deLa.left + deLa.width / 2, y = deLa.top + deLa.height / 2;
  const dx = tinta.left + tinta.width / 2 - x, dy = tinta.top + tinta.height / 2 - y;

  const eticheta = el("div", { class: "castig" }, text);
  eticheta.style.left = `${x}px`;
  eticheta.style.top = `${y}px`;
  eticheta.style.animationDelay = `${intarziere}ms`;
  joc.append(eticheta);
  eticheta.addEventListener("animationend", () => eticheta.remove());

  if (calm()) return new Promise((r) => setTimeout(r, 400 + intarziere));
  const n = 5;
  const zboruri = [];
  for (let i = 0; i < n; i++) {
    const orizontal = el("div", { class: "banut-zbor" });
    const vertical = el("div", { html: contor.querySelector("svg").outerHTML });
    orizontal.append(vertical);
    orizontal.style.left = `${x + (i - 2) * 14}px`;
    orizontal.style.top = `${y}px`;
    joc.append(orizontal);
    const t = { duration: 750, delay: intarziere + 120 + i * 80, fill: "both" };
    // sideways: steady; up: starts fast and slows down near the top (like a throw)
    orizontal.animate([{ transform: "translateX(0)" }, { transform: `translateX(${dx - (i - 2) * 14}px)` }],
      { ...t, easing: "cubic-bezier(.4, 0, .6, 1)" });
    // each keyframe can carry its own easing for the stretch after it:
    // pop up quickly (ease-out), then speed up toward the counter (ease-in)
    const zbor = vertical.animate([
      { transform: "translateY(0) scale(0.4)", opacity: 0, easing: "ease-out" },
      { transform: "translateY(-2.5rem) scale(1.1)", opacity: 1, offset: 0.2, easing: "cubic-bezier(.55, 0, .9, .6)" },
      { transform: `translateY(${dy}px) scale(0.7)`, opacity: 1 },
    ], t);
    zboruri.push(zbor.finished.then(() => {
      orizontal.remove();
      contor.classList.remove("primeste"); void contor.offsetWidth; contor.classList.add("primeste");
    }, () => orizontal.remove()));
  }
  return Promise.all(zboruri);
}

export function toast(text, ms = 3500) {
  const t = el("div", { class: "toast" }, text);
  document.getElementById("joc").append(t);
  setTimeout(async () => {
    await ascunde(t, [{ transform: "translate(-50%, 0)", opacity: 1 }, { transform: "translate(-50%, -120%)", opacity: 0 }], 300);
    t.remove();
  }, ms);
}
