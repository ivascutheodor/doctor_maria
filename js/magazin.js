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
import { aplicaDecor, puneLucru, scoateLucru, esteAfara } from "./decor.js";
const pusDeoparte = (cheie) => !!date.obiecte[cheie]?.slot && !esteAfara(cheie);   // owned but not out = in the cupboard (the letter has no place)

let ajutor = null;
let svgIncarcat = false;
let date = null;
let bulaTimer = null;

// where things stand on the front view, in px of its 1200 × 945 picture
const XS = [672, 810, 948, 1062];
const RAFTURI = [{ y: 500, raft: "Muffy" }, { y: 650, raft: "Camera" }, { y: 800, raft: "Flori" }];
const VITRINA = { y: 344, xs: [700, 860, 1020] };

// What is on the shelves during this visit. It is chosen when Maria walks in and stays the
// same until she leaves: a thing she buys shows "✓" now, and next time its place is taken
// by the next thing in line (date.ordine_rafturi), so the shelves never empty out.
let afisate = null;
function alegeAfisate() {
  const cump = s().cumparate || {};
  const gr = s().gradina;
  const folosite = new Set([...(gr?.ghivece || []).filter(Boolean).map((g) => g.id), ...Object.keys(gr?.ierbar || {})]);
  const luat = (c) => (c.startsWith("flori:") ? folosite.has(c.slice(6)) : !!cump[c]);
  const vechi = s().rafturi || {};
  // Each place on a shelf keeps its thing until it is bought; then the NEXT thing in line
  // takes exactly that place (the others don't shift), the next time she walks in.
  const umple = (cheie, lista, n) => {
    const rand = (vechi[cheie] || []).slice(0, n);
    const coada = lista.filter((c) => !luat(c) && !rand.includes(c));
    for (let i = 0; i < n; i++) if (!rand[i] || luat(rand[i])) rand[i] = coada.shift() || null;
    return rand;
  };
  afisate = {
    Muffy: umple("Muffy", date.ordine_rafturi.Muffy, 4),
    Camera: umple("Camera", date.ordine_rafturi.Camera, 4),
    Flori: umple("Flori", date.ordine.map((id) => `flori:${id}`), 4),
    Vitrina: umple("Vitrina", date.ordine_rafturi.Vitrina, 3),
  };
  s().rafturi = afisate;
  salveaza();
}

export function initMagazin(helpers) {
  ajutor = helpers;
}

const BUTOANE = [
  { id: "clinica", text: "Clinica", parte: "stanga", actiune: () => iesi() },
  { id: "rafturi", text: "Rafturi", parte: "dreapta", actiune: () => deschideRafturi() },
  { id: "dulap", text: "Dulapul meu", parte: "dreapta", actiune: () => dulap() },
  { id: "flori", text: "Toate florile", parte: "dreapta", actiune: () => catalog() },
];

export async function deschideMagazin() {
  date = await incarcaDate();
  alegeAfisate();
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
  afisate = null;   // next visit: bought things make room for new ones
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
const peMuffy = (cheie) => !!date.obiecte[cheie]?.pe_muffy;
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
  if (!afisate) alegeAfisate();
  // an empty place (everything in that row is bought) just stays empty
  RAFTURI.forEach((r) => afisate[r.raft].forEach((c, i) => c && pune(c, XS[i], r.y, c.startsWith("flori:") ? 1.9 : 2.1, r.y + 11)));
  afisate.Vitrina.forEach((c, i) => c && pune(c, VITRINA.xs[i], VITRINA.y, 2.5, 220));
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
        el("button", { class: "buton-rotund", onclick: inchideRafturi }, el("span", { class: "cerc", html: ICOANE.inapoi }), "Afară")),
      el("nav", { class: "butoane", id: "rafturi-dreapta" },
        el("button", { class: "buton-rotund", onclick: dulap }, el("span", { class: "cerc", html: ICOANE.dulap }), "Dulapul meu")));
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
const LA_SLOT = {
  cap: "Se poartă pe cap.", ochi: "Pentru ochii lui Muffy.", gat: "Se poartă la gât.", ureche: "Se prinde de urechea lui Muffy.",
  spate: "Se poartă pe spate.", covor: "Stă pe podea, lângă patul de consultații.", fotoliu: "Stă în colțul clinicii.",
  birou: "Stă pe biroul tău.", tablou: "Se agață pe peretele clinicii.", pervaz: "Stă pe pervazul ferestrei.",
  perna: "Stă lângă culcușul lui Muffy.", jucarie: "Pentru joaca lui Muffy.", colt: "Stă în colțul din dreapta al clinicii.",
};
// "the lamp goes to the cupboard" note, when the new thing takes an occupied place
function ocupat(cheie) {
  const o = date.obiecte[cheie];
  const acolo = Object.keys(s().cumparate || {}).filter((c) => c !== cheie && date.obiecte[c]?.slot === o.slot && !pusDeoparte(c));
  return acolo.length ? ` Acum e acolo: ${acolo.map((c) => date.obiecte[c].nume).join(", ")}. Trece în dulap, le schimbi oricând.` : "";
}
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
        el("p", { class: "rezumat" }, (UNDE[cheie] || LA_SLOT[o.slot] || "") + (o.slot ? ocupat(cheie) : "")),
        el("div", { class: "rand" },
          el("button", { class: "buton", onclick: () => confirma(cheie) }, `Cumpără · ${text}`),
          el("button", { class: "buton secundar", onclick: ajutor.inchidePanou }, "Nu acum")))));
}

async function confirma(cheie) {
  const o = date.obiecte[cheie];
  if (!arePret(o.pret)) return ajutor.inchidePanou();
  if (o.pret.banuti) s().banuti -= o.pret.banuti; else s().inimioare -= o.pret.inimioare;
  s().cumparate[cheie] = Date.now();
  if (o.slot) puneLucru(cheie);   // out right away; what was in its place goes to the cupboard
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
  const stare = deoparte ? `Acum stă în dulap. Revine oricând vrei, gratis.${ocupat(cheie)}`
    : peMuffy(cheie) ? "Acum e pe Muffy." : "Acum e în clinică.";
  const actiune = peMuffy(cheie) ? (deoparte ? "Pune pe Muffy" : "Scoate de pe Muffy")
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
  const acumScos = !pusDeoparte(cheie);
  let mutate = [];
  if (acumScos) scoateLucru(cheie); else mutate = puneLucru(cheie);
  ajutor.inchidePanou();
  aplicaDecor();
  if ($("#raft-lucruri")) deseneazaRafturi();
  const text = acumScos ? `Am pus în dulap: ${numele(cheie)}. Revine oricând din „Dulapul meu”.`
    : date.obiecte[cheie].mesaj + (mutate.length ? ` (În dulap: ${mutate.join(", ")}.)` : "");
  if ($("#rafturi") && !$("#rafturi").hidden) spune(text, 5000); else ajutor.toast(text);
}

// "Dulapul meu": everything she owns (not flowers), to put on / take off. Grouped like the shelves.
function dulap() {
  const cump = s().cumparate || {};
  const ale = Object.keys(cump).filter((c) => date.obiecte[c]);
  if (!ale.length) {
    ajutor.panou("Dulapul meu", null, el("p", { class: "rezumat" }, "E gol deocamdată. Tot ce cumperi din magazin ajunge aici: de aici le pui și le scoți oricând, gratis."));
    return;
  }
  const grupa = (titlu, filtru) => {
    const lista = ale.filter(filtru);
    if (!lista.length) return null;
    return el("div", { class: "dulap-grupa" }, el("h3", {}, titlu),
      el("div", { class: "dulap-lista" }, ...lista.map((c) => {
        const tag = c === "scrisoare" ? "citește" : pusDeoparte(c) ? "în dulap" : peMuffy(c) ? "✓ pe Muffy" : "✓ în clinică";
        return el("button", { class: `dulap-lucru${pusDeoparte(c) ? " deoparte" : ""}`, onclick: () => (c === "scrisoare" ? scrisoare() : pusSauScos(c)) },
          el("span", { class: "desen", html: desenLucru(c) }), el("b", {}, numele(c)), el("small", {}, tag));
      })));
  };
  ajutor.panou("Dulapul meu", "Atinge un lucru ca să-l pui sau să-l scoți. Totul e gratis, de câte ori vrei.",
    grupa("Pentru Muffy", (c) => peMuffy(c)),
    grupa("Pentru clinică", (c) => !peMuffy(c) && c !== "scrisoare"),
    grupa("Doar pentru tine", (c) => c === "scrisoare"));
}

// Theo's letter: his own words (2026-12-29), only the diacritics and punctuation were added.
// One line = one paragraph.
const SCRISOARE = [
  "Dragă Maria,",
  "Am făcut jocul ăsta pentru că voiam să fiu alături de tine și când înveți, chiar și atunci când nu pot fi acolo. Când ți se pare totul prea greu, mai poți încerca să faci niște cazuri, aici nu pune nimeni presiune pe tine, nici eu, nici Muffy, nici pacienții. Nu trebuie să știi totul din prima ca să fiu mândru de tine, sunt deja cel mai mândru, în primul rând pentru cine ești și pentru ce ai realizat până acum. Sunt sigur că anul viitor va fi anul tău și vom fi acolo cu toții pentru tine.",
  "Poate într-o zi o să ai o clinică adevărată, cu Muffy la picioare și cu un halat pe care scrie numele tău.",
  "Te iubesc,",
  "Theo",
];
function scrisoare() {
  ajutor.panou("O scrisoare pentru tine", null,
    el("div", { class: "scrisoare" }, SCRISOARE.map((r) => el("p", {}, r))));
}
