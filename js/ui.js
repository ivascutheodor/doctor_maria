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
  lacat: `<svg viewBox="0 0 24 24"><rect x="5" y="10" width="14" height="11" rx="2.5" fill="#fff"/><path d="M8 10V8a4 4 0 0 1 8 0v2" stroke="#fff" stroke-width="2.6" fill="none"/></svg>`,

  // examination tools
  stetoscop: S(`<path d="M14 8v10a8 8 0 0 0 16 0V8" stroke="#ee6f86" stroke-width="3"/><path d="M22 26v6a7 7 0 0 0 14 0v-4" stroke="#ee6f86" stroke-width="3"/><circle cx="36" cy="24" r="4.5" fill="#dfe4ee" stroke="#7d8aa3" stroke-width="2.5"/>`),
  termometru: S(`<path d="M20 30V10a4 4 0 0 1 8 0v20a7 7 0 1 1-8 0z" fill="#fff" stroke="#7d8aa3" stroke-width="2.5"/><circle cx="24" cy="35" r="4" fill="#ee6f86"/><path d="M24 33V17" stroke="#ee6f86" stroke-width="3"/>`),
  intrebare: S(`<path d="M8 12a5 5 0 0 1 5-5h22a5 5 0 0 1 5 5v14a5 5 0 0 1-5 5H20l-8 7v-7h1a5 5 0 0 1-5-5z" fill="#fff8ee" stroke="#c98d6c" stroke-width="2.5"/><path d="M20 15a4 4 0 1 1 5.5 3.7c-1 .5-1.5 1.2-1.5 2.3" stroke="#c98d6c" stroke-width="2.6"/><circle cx="24" cy="25" r="1.5" fill="#c98d6c"/>`),
  lupa: S(`<circle cx="20" cy="20" r="11" fill="#e6f4fb" stroke="#5f8fb3" stroke-width="3"/><path d="M28 28l11 11" stroke="#a87a4f" stroke-width="5"/><path d="M15 16a6 6 0 0 1 5-3" stroke="#fff" stroke-width="2.5"/>`),
  analize: S(`<path d="M18 6h12M20 6v30a4 4 0 0 0 8 0V6" fill="#fff" stroke="#7d8aa3" stroke-width="2.5"/><path d="M20 22h8v14a4 4 0 0 1-8 0z" fill="#ee6f86"/><path d="M10 40h28" stroke="#c9c3d6" stroke-width="2.5"/>`),
  microscop: S(`<path d="M20 8l6 3-7 14-6-3z" fill="#dfe4ee" stroke="#5d6b8a" stroke-width="2.5"/><path d="M14 40h24M30 40a10 10 0 0 0-6-17" stroke="#5d6b8a" stroke-width="3"/><path d="M16 30h12" stroke="#5d6b8a" stroke-width="3"/>`),
  laborator_unealta: S(`<path d="M19 8h10M21 8v12L11 36a3 3 0 0 0 2.6 4.5h20.8A3 3 0 0 0 37 36L27 20V8" fill="#e7e6fb" stroke="#7a74c4" stroke-width="2.5"/><path d="M15 31h18l3 6H12z" fill="#a9a3ee"/>`),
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
};
export const icoanaUnealta = (u) => ICOANE[u === "laborator" ? "laborator_unealta" : u] || ICOANE.lupa;

// ---------- counters at the top right ----------
import { s } from "./stare.js";

export function actualizeazaContoare(animat = false) {
  for (const [id, val] of [["c-banuti", s().banuti], ["c-inimioare", s().inimioare]]) {
    const c = document.getElementById(id);
    const span = c.querySelector("span");
    if (span.textContent !== String(val)) {
      span.textContent = val;
      if (animat) { c.classList.remove("creste"); void c.offsetWidth; c.classList.add("creste"); }
    }
  }
}

// A "+10" that flies from a point on screen to its counter.
export function zboaraCastig(text, deLa, spre) {
  const tinta = document.getElementById(spre).getBoundingClientRect();
  const x = deLa.left + deLa.width / 2, y = deLa.top + deLa.height / 2;
  const f = el("div", { class: "castig" }, text);
  f.style.left = `${x}px`;
  f.style.top = `${y}px`;
  f.style.setProperty("--dx", `${tinta.left + 20 - x}px`);
  f.style.setProperty("--dy", `${tinta.top + 10 - y}px`);
  document.getElementById("joc").append(f);
  f.addEventListener("animationend", () => f.remove());
}

export function toast(text, ms = 3500) {
  const t = el("div", { class: "toast" }, text);
  document.getElementById("joc").append(t);
  setTimeout(() => t.remove(), ms);
}
