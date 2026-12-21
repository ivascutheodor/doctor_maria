// Magazinul — Muffy's Christmas stall in front of the clinic.
//
// Two views of the same place: the overview (the stall in the snow, isometric like
// every room) and, after a tap, the front view of the shelves, where prices are big
// enough to read. Everything on the shelves is a button laid over the picture, so
// prices, "pale" (can't afford yet) and "already yours" change with the wallet.

import { s, salveaza } from "./stare.js";
import { el, $, asteapta, ICOANE, actualizeazaContoare } from "./ui.js";
import { alege } from "./aleator.js";
import { ascunde, anim, USOR, IESIRE_BULA } from "./miscare.js";
import { incarcaDate, alegeFloare, catalog } from "./gradina.js";
import { aplicaDecor } from "./decor.js";

let ajutor = null;
let svgIncarcat = false;
let date = null;
let bulaTimer = null;

// where things stand on the front view, in px of its 1200 × 945 picture
const XS = [672, 810, 948, 1062];
const RAFTURI = [
  { y: 500, lucruri: ["fundita", "perna", "jucarie", "pelerina"] },                       // Muffy
  { y: 650, lucruri: ["lampa", "covor", "tablou", "fotoliu"] },                           // Camera
  { y: 800, lucruri: ["flori:lalea", "flori:narcisa", "flori:gerbera", "flori:camelie"] },// Flori
];
const VITRINA = { y: 344, xs: [700, 860, 1020], lucruri: ["scrisoare", "glob", "coronita"] };

export function initMagazin(helpers) {
  ajutor = helpers;
}

const BUTOANE = [
  { id: "clinica", text: "Clinica", parte: "stanga", actiune: () => iesi() },
  { id: "rafturi", text: "Rafturi", parte: "dreapta", actiune: () => deschideRafturi() },
  { id: "flori", text: "Toate florile", parte: "dreapta", actiune: () => catalog() },
];

export async function deschideMagazin() {
  date = await incarcaDate();
  const sec = $("#magazin");
  if (!svgIncarcat) {
    $("#camera-magazin").innerHTML = await fetch("assets/magazin.svg").then((r) => r.text());
    svgIncarcat = true;
    for (const parte of ["stanga", "dreapta"]) {
      const nav = $(`#magazin-${parte}`);
      BUTOANE.filter((b) => b.parte === parte).forEach((b, i) => {
        const btn = el("button", { class: "buton-rotund", id: `bm-${b.id}` }, el("span", { class: "cerc", html: ICOANE[b.id] }), b.text);
        btn.style.animationDelay = `${0.2 + i * 0.12}s`;
        btn.addEventListener("click", b.actiune);
        nav.append(btn);
      });
    }
    $("#taraba").addEventListener("click", deschideRafturi);
  }
  sec.hidden = false;
  sec.classList.remove("pleaca");
  void sec.offsetWidth;
  sec.classList.add("intra");
}

async function iesi() {
  const sec = $("#magazin");
  sec.classList.remove("intra");
  sec.classList.add("pleaca");
  await asteapta(450);
  sec.hidden = true;
  sec.classList.remove("pleaca");
  ajutor.laIesire?.();
}

// ---------- the front view ----------
function spune(text, ms = 4500) {
  const b = $("#bula-rafturi");
  if (!b) return;
  const nou = b.cloneNode(false);
  nou.hidden = false;
  nou.append(el("p", {}, text));
  b.replaceWith(nou);
  clearTimeout(bulaTimer);
  if (ms) bulaTimer = setTimeout(() => ascunde(nou, IESIRE_BULA), ms);
}

const arePret = (p) => (p.banuti ? s().banuti >= p.banuti : s().inimioare >= p.inimioare);
const pretul = (cheie) => (cheie.startsWith("flori:") ? date.plante[cheie.slice(6)].pret : date.obiecte[cheie].pret);
const numele = (cheie) => (cheie.startsWith("flori:") ? date.plante[cheie.slice(6)].nume : date.obiecte[cheie].nume);
const alTau = (cheie) => !cheie.startsWith("flori:") && s().cumparate[cheie];
// Bought things can be taken off / put away and put back, for free, as often as she likes.
const PE_MUFFY = ["fundita", "pelerina", "coronita"];
const peMuffy = (cheie) => PE_MUFFY.includes(cheie);
const pusDeoparte = (cheie) => !!s().scoase?.[cheie];
function textEticheta(cheie) {
  if (cheie === "scrisoare") return "✓ a ta";
  if (pusDeoparte(cheie)) return "în dulap";
  return peMuffy(cheie) ? "✓ pe Muffy" : "✓ în clinică";
}

function desenLucru(cheie) {
  if (cheie.startsWith("flori:")) {
    const p = date.plante[cheie.slice(6)];
    return `<svg viewBox="-35 -70 70 72"><path d="M-11,-16 L11,-16 L9,0 L-9,0 Z" fill="#d98c5f" stroke="#a8673f" stroke-width="1.5"/>` +
      `<rect x="-13" y="-19" width="26" height="5" rx="2" fill="#e39a6c"/><g transform="translate(0,-17) scale(0.42)">${p.floare}</g></svg>`;
  }
  return `<svg viewBox="-35 -55 70 57">${date.obiecte[cheie].svg}</svg>`;
}

function deseneazaRafturi() {
  const strat = $("#raft-lucruri");
  strat.replaceChildren();
  const pune = (cheie, x, y, k, sus) => {
    const p = pretul(cheie);
    const tau = alTau(cheie);
    const b = el("button", { class: `lucru${tau ? " al-tau" : arePret(p) ? "" : " pal"}`, "aria-label": numele(cheie), onclick: () => cumpara(cheie) },
      el("span", { class: "desen", html: desenLucru(cheie) }));
    const lat = 70 * k, inalt = (cheie.startsWith("flori:") ? 72 : 57) * k;
    b.style.left = `${((x - lat / 2) / 1200) * 100}%`;
    b.style.top = `${((y - inalt) / 945) * 100}%`;
    b.style.width = `${(lat / 1200) * 100}%`;
    b.style.height = `${(inalt / 945) * 100}%`;
    const t = el("span", { class: `eticheta-pret${tau ? ` al-tau${pusDeoparte(cheie) ? " in-dulap" : ""}` : arePret(p) ? "" : " pal"}`,
      html: tau ? `<b>${textEticheta(cheie)}</b>` : (p.banuti ? ICOANE.banut : ICOANE.inimioara) + `<b>${p.banuti || p.inimioare}</b>` });
    t.style.left = `${(x / 1200) * 100}%`;
    t.style.top = `${(sus / 945) * 100}%`;
    t.addEventListener("click", () => cumpara(cheie));
    strat.append(b, t);
  };
  RAFTURI.forEach((r) => r.lucruri.forEach((c, i) => pune(c, XS[i], r.y, c.startsWith("flori:") ? 1.9 : 2.1, r.y + 11)));
  VITRINA.lucruri.forEach((c, i) => pune(c, VITRINA.xs[i], VITRINA.y, 2.5, 220));
}

export async function deschideRafturi() {
  date = await incarcaDate();
  const r = $("#rafturi");
  if (!r.dataset.gata) {
    r.dataset.gata = "1";
    r.replaceChildren(
      el("div", { class: "cutie" },
        el("img", { class: "fundal", src: "assets/magazin_rafturi.svg", alt: "" }),
        el("div", { id: "raft-lucruri" }),
        el("button", { class: "toate-florile", onclick: () => catalog() }, "Toate cele 25 de flori  →"),
        el("div", { id: "bula-rafturi", class: "bula", hidden: true }, el("p"))),
      el("nav", { class: "butoane", id: "rafturi-stanga" },
        el("button", { class: "buton-rotund", onclick: inchideRafturi }, el("span", { class: "cerc", html: ICOANE.inapoi }), "Afară")));
  }
  deseneazaRafturi();
  r.hidden = false;
  anim(r, [{ opacity: 0 }, { opacity: 1 }], 300, "ease");
  anim(r.querySelector(".cutie"), [{ transform: "scale(0.55) translateY(-12%)", opacity: 0.3 }, { transform: "none", opacity: 1 }], 560, USOR.intrare);
  await asteapta(450);
  const n = s().banuti, h = s().inimioare;
  spune(n || h ? alege(["Ce-ți place azi, Dr. Maria?", "Totul e făcut cu lăbuța mea! 🐾", "Prețurile pale te așteaptă: mai strânge puțin!"], Math.random)
    : "Bine ai venit! Bănuții îi câștigi în clinică, la fiecare pacient. 💛", 5000);
}

async function inchideRafturi() {
  const r = $("#rafturi");
  anim(r.querySelector(".cutie"), [{ transform: "none", opacity: 1 }, { transform: "scale(0.6) translateY(-10%)", opacity: 0 }], 380, USOR.iesire);
  await ascunde(r, [{ opacity: 1 }, { opacity: 0 }], 380);
}

// ---------- buying ----------
const UNDE = {
  lampa: "O pui pe biroul din clinică.", covor: "Îl pui lângă patul de consultații.",
  tablou: "Îl agăți pe peretele clinicii.", fotoliu: "Îl pui în colțul clinicii.",
  fundita: "Muffy o poartă pe ureche.", perna: "O pui lângă culcușul lui Muffy.",
  jucarie: "Muffy are cu ce se juca.", pelerina: "Muffy o poartă ca o super-asistentă.",
  scrisoare: "O scrisoare sigilată, doar pentru tine. ✉️", glob: "Îl pui pe pervazul clinicii.",
  coronita: "Muffy o poartă: regina clinicii.",
};
function cumpara(cheie) {
  if (cheie === "scrisoare" && alTau(cheie)) return scrisoare();
  if (alTau(cheie)) return pusSauScos(cheie);
  if (cheie.startsWith("flori:")) return alegeFloare(cheie.slice(6));
  const o = date.obiecte[cheie];
  const p = o.pret;
  if (!arePret(p)) {
    const lipsa = p.banuti ? `${p.banuti - s().banuti} bănuți` : `${p.inimioare - s().inimioare} ${p.inimioare - s().inimioare === 1 ? "inimioară" : "inimioare"}`;
    spune(`Pentru ${o.nume.toLowerCase()} mai ai nevoie de ${lipsa}. Hai la clinică, pacienții te așteaptă! 💪`, 5000);
    return;
  }
  const text = p.banuti ? `${p.banuti} bănuți` : `${p.inimioare} ${p.inimioare === 1 ? "inimioară" : "inimioare"}`;
  ajutor.panou(o.nume, o.raft === "Vitrina" ? "Din vitrina cu inimioare" : `De pe raftul „${o.raft}”`,
    el("div", { class: "alege-floare" },
      el("div", { class: "stanga" }, el("span", { class: "desen mare", html: desenLucru(cheie) }), el("b", {}, o.nume)),
      el("div", { class: "dreapta" },
        el("p", { class: "rezumat" }, UNDE[cheie]),
        el("div", { class: "rand" },
          el("button", { class: "buton", onclick: () => confirma(cheie) }, `Cumpără · ${text}`),
          el("button", { class: "buton secundar", onclick: ajutor.inchidePanou }, "Nu acum")))));
}

async function confirma(cheie) {
  const o = date.obiecte[cheie];
  if (!arePret(o.pret)) return ajutor.inchidePanou();
  if (o.pret.banuti) s().banuti -= o.pret.banuti; else s().inimioare -= o.pret.inimioare;
  s().cumparate[cheie] = Date.now();
  salveaza();
  actualizeazaContoare(true);
  ajutor.inchidePanou();
  aplicaDecor();
  deseneazaRafturi();
  if (cheie === "scrisoare") { await asteapta(300); return scrisoare(); }
  spune(o.mesaj, 5000);
}

// A thing she already owns: show where it is and offer to take it off / put it back.
function pusSauScos(cheie) {
  const o = date.obiecte[cheie];
  const deoparte = pusDeoparte(cheie);
  const stare = deoparte ? "Acum stă în dulapul magazinului. Revine oricând vrei, gratis."
    : peMuffy(cheie) ? "Muffy o poartă acum." : "Acum e în clinică.";
  const actiune = peMuffy(cheie) ? (deoparte ? "Pune-o pe Muffy" : "Scoate-o de pe Muffy")
    : (deoparte ? "Pune în clinică" : "Scoate din clinică");
  ajutor.panou(o.nume, "Cumpărat deja. Poți să scoți și să pui la loc oricând, fără bănuți.",
    el("div", { class: "alege-floare" },
      el("div", { class: "stanga" }, el("span", { class: "desen mare", html: desenLucru(cheie) }), el("b", {}, o.nume)),
      el("div", { class: "dreapta" },
        el("p", { class: "rezumat" }, stare),
        el("div", { class: "rand" },
          el("button", { class: "buton", onclick: () => comuta(cheie) }, actiune),
          el("button", { class: "buton secundar", onclick: ajutor.inchidePanou }, "Lasă așa")))));
}

function comuta(cheie) {
  const scoase = (s().scoase ||= {});
  const acumScos = !scoase[cheie];
  if (acumScos) scoase[cheie] = true; else delete scoase[cheie];
  salveaza();
  ajutor.inchidePanou();
  aplicaDecor();
  deseneazaRafturi();
  spune(acumScos
    ? (peMuffy(cheie) ? "Gata, Muffy a pus-o deoparte. O găsești aici pe raft când o vrei înapoi." : `${numele(cheie)}: acum stă în dulap. De aici revine în clinică oricând.`)
    : date.obiecte[cheie].mesaj, 4500);
}

// Theo's letter. The text is Theo's to write: edit SCRISOARE below.
const SCRISOARE = [
  "Dragă Dr. Maria,",
  "(Aici Theo îți scrie ceva doar pentru tine.)",
  "Cu drag, Theo",
];
function scrisoare() {
  ajutor.panou("O scrisoare pentru tine", null,
    el("div", { class: "scrisoare" }, SCRISOARE.map((r) => el("p", {}, r))));
}
