// Clinica lui Muffy — start of the game.
//
// The game is "event-driven": nothing runs in a loop. The page waits, and when
// Maria taps something, a function runs and changes the screen. Animations are
// done by CSS (the browser's own animation engine), which is smoother and lighter
// than redrawing the picture ourselves every frame.

import { incarca, salveaza, s, cerePastrare } from "./stare.js";
import { incarcaBanca, capitole, pregatesteZiua, cheamaInca, caz, numePacient, contor, pachetCurent } from "./cazuri.js";
import { deschideVizita } from "./vizita.js";
import { portret } from "./pacienti.js";
import { el, $, asteapta, ICOANE, actualizeazaContoare } from "./ui.js";
import { alege } from "./aleator.js";
import { initLaborator, deschideLaborator, probeAsteapta, probaDinCapitol } from "./laborator.js";

const joc = $("#joc");
let bulaTimer = null;

function spune(text, ms = 4200) {
  const b = $("#bula");
  const nou = b.cloneNode(false);           // a fresh bubble replays the pop-in animation
  nou.hidden = false;
  nou.append(el("p", {}, text));
  b.replaceWith(nou);
  clearTimeout(bulaTimer);
  if (ms) bulaTimer = setTimeout(() => (nou.hidden = true), ms);
}

// ---------- the round buttons on the edges ----------
const BUTOANE = [
  { id: "sala", text: "Sala de așteptare", parte: "stanga", actiune: () => salaDeAsteptare() },
  { id: "jurnal", text: "Jurnal", parte: "stanga", actiune: () => jurnal() },
  { id: "laborator", text: "Laborator", parte: "stanga", actiune: () => deschideLaborator() },
  { id: "gradina", text: "Grădina", parte: "dreapta", inCurand: "Grădina doarme sub zăpadă. În curând plantăm mușețel, lavandă și mentă! 🌱" },
  { id: "magazin", text: "Magazin", parte: "dreapta", inCurand: "Magazinul se deschide în curând. Strânge bănuți pentru decorațiuni! 🎄" },
  { id: "calendar", text: "Calendar", parte: "dreapta", inCurand: "Calendarul cu abțibilduri vine în curând! 📅" },
];

function deseneazaButoane() {
  for (const parte of ["stanga", "dreapta"]) {
    const nav = $(`#butoane-${parte}`);
    nav.replaceChildren();
    BUTOANE.filter((b) => b.parte === parte).forEach((b, i) => {
      const btn = el("button", { class: `buton-rotund${b.inCurand ? " inchis" : ""}`, id: `b-${b.id}` },
        el("span", { class: "cerc", html: ICOANE[b.id] }),
        b.text);
      btn.style.animationDelay = `${0.1 + i * 0.12}s`;
      if (b.inCurand) btn.append(el("span", { class: "lacat", html: ICOANE.lacat }));
      btn.addEventListener("click", () => (b.actiune ? b.actiune() : spune(b.inCurand, 5000)));
      nav.append(btn);
    });
    nav.hidden = false;
  }
  actualizeazaInsigna();
}

function actualizeazaInsigna() {
  for (const [id, n] of [["#b-sala", s().zi?.coada.length || 0], ["#b-laborator", probeAsteapta()]]) {
    const btn = $(id);
    if (!btn) continue;
    btn.querySelector(".insigna")?.remove();
    if (n) btn.append(el("span", { class: "insigna" }, n));
  }
}

// ---------- panels ----------
function panou(titlu, sub, ...continut) {
  const p = $("#panou");
  p.replaceChildren(el("div", { class: "foaie" },
    el("button", { class: "inchide", "aria-label": "Închide", onclick: inchidePanou }, "×"),
    el("h2", {}, titlu),
    sub && el("p", { class: "sub" }, sub),
    ...continut));
  p.hidden = false;
}
function inchidePanou() { $("#panou").hidden = true; }
$("#panou").addEventListener("click", (e) => { if (e.target.id === "panou") inchidePanou(); });

function incepeVizita(item) {
  inchidePanou();
  deschideVizita(item, { laInchidere: inapoiInClinica });
}

function inapoiInClinica() {
  actualizeazaInsigna();
  actualizeazaContoare();
  const n = s().zi.coada.length;
  spune(n ? `Mai ${n === 1 ? "așteaptă un pacient" : `așteaptă ${n} pacienți`} în sală.` : alege([
    "Ai terminat pacienții de azi! Sunt mândră de tine. 💛",
    "Gata pe azi! Acum poți să te odihnești, sau să mai chemi un pacient. 🐾",
  ], Math.random), 5000);
}

function salaDeAsteptare() {
  const coada = s().zi.coada;
  const carduri = coada.map((item) => {
    const p = caz(item.id);
    const { nume, detalii } = numePacient(p);
    return el("button", { class: "card-pacient", onclick: () => incepeVizita(item) },
      el("div", { class: "poza", html: portret(nume) }),
      el("div", {},
        el("b", {}, nume),
        detalii && el("small", {}, detalii),
        el("div", {},
          el("span", { class: "eticheta biologie" }, "Biologie"),
          item.control && " ",
          item.control && el("span", { class: "eticheta control" }, "Control"))));
  });
  const chemaInca = () => {
    const p = cheamaInca();
    if (p) salaDeAsteptare(); else spune("Nu mai sunt pacienți noi deocamdată. 🐾");
    actualizeazaInsigna();
  };
  panou("Sala de așteptare",
    coada.length ? "Alege pe cine vrei să consulți." : null,
    coada.length
      ? el("div", { class: "pacienti" }, carduri)
      : el("div", { class: "gol" },
          el("p", {}, "Ai consultat toți pacienții de azi! Muffy e foarte mândră de tine. 💛"),
          el("button", { class: "buton secundar", onclick: chemaInca }, "Mai cheamă un pacient")));
}

// The journal shows the shelf of textbooks: one book per chapter with its counter.
function jurnal(doar = null) {
  const raft = (materie, titlu, culoare) => el("div", { class: "raft" },
    el("h3", {}, titlu),
    el("div", { class: "carti" }, capitole().filter((c) => c.materie === materie).map((c) => {
      const k = contor(c);
      const pc = pachetCurent(c);
      const carte = el("div", { class: "carte", style: `--culoare:${culoare}` },
        el("span", { class: "cotor" }),
        el("div", {},
          el("b", {}, c.titlu),
          el("small", {}, pc.ultimul && pc.rezolvate === pc.total
            ? "Toate cazurile rezolvate! 🎉"
            : `Pachetul ${pc.nr}: ${pc.rezolvate} din ${pc.total} rezolvate`),
          el("div", { class: "bara" }, el("i", { style: `width:${(100 * pc.rezolvate) / Math.max(1, pc.total)}%` }))),
        el("div", { class: "scor", title: "corecte din prima / cazuri deblocate" }, `${k.corecte}/${k.total}`),
        el("button", { class: "buton secundar", onclick: async () => {
          if (materie === "chimie") {
            inchidePanou();
            if (!(await probaDinCapitol(c.chapter_id))) spune("Ai rezolvat tot din capitolul ăsta! 🎉");
            return;
          }
          const p = cheamaInca(c.chapter_id);
          if (p) incepeVizita(s().zi.coada[0]);
          else spune("Ai rezolvat tot din capitolul ăsta! 🎉");
        } }, materie === "chimie" ? "Adu o probă de aici" : "Cheamă un pacient de aici"));
      return carte;
    })));
  panou(doar === "chimie" ? "Caietul de laborator" : "Jurnalul meu medical",
    "Numărul mare arată cazurile rezolvate corect din prima, din cele deblocate. Când termini un pachet de 10, se deblochează următorul.",
    doar !== "chimie" && raft("biologie", "Biologie", "#8fd0c0"),
    doar !== "biologie" && raft("chimie", "Chimie", "#a9a3ee"));
}

// ---------- start ----------
async function porneste() {
  incarca();
  cerePastrare();
  if ("serviceWorker" in navigator) navigator.serviceWorker.register("sw.js").catch((e) => console.warn(e));

  joc.classList.add("noapte");
  // the room is put straight into the page (not as an <img>), so CSS can animate its lights
  const [svg] = await Promise.all([
    fetch("assets/camera.svg").then((r) => r.text()),
    incarcaBanca(),
  ]);
  $("#camera").innerHTML = svg;
  pregatesteZiua("clinica");
  pregatesteZiua("laborator");
  initLaborator({
    panou, inchidePanou,
    jurnal: () => jurnal("chimie"),
    laIesire: (ramaneInLab) => { actualizeazaInsigna(); if (!ramaneInLab) inapoiInClinica(); },
  });
  actualizeazaContoare();

  await asteapta(1200);
  $("#indemn").hidden = false;
  joc.addEventListener("pointerdown", trezeste, { once: true });
}

async function trezeste() {
  $("#indemn").hidden = true;
  joc.classList.remove("noapte");
  joc.classList.add("zi");
  await asteapta(1000);
  spune("Bună dimineața, Dr. Maria!", 0);
  $("#contoare").hidden = false;
  deseneazaButoane();
  await asteapta(2600);
  const n = s().zi.coada.length;
  spune(n
    ? `Avem ${n === 1 ? "un pacient" : `${n} pacienți`} în sala de așteptare. Când ești gata, apasă pe „Sala de așteptare”.`
    : "Azi e liniște în clinică. Poți să mai chemi un pacient din sala de așteptare.", 7000);

  $("#muffy").addEventListener("click", () => {
    const m = $("#muffy");
    m.classList.remove("miau"); void m.offsetWidth; m.classList.add("miau");
    spune(alege(["Miau! 🐾", "Prrr... 💛", "Tu poți, Dr. Maria!", "Încă un pacient și facem o pauză de joacă?", "Sunt cea mai mândră asistentă din lume."], Math.random), 2600);
  });
  $("#muffy").addEventListener("animationend", (e) => {
    if (e.animationName === "sare-din-pat") $("#muffy").classList.add("asezata");
  });
  salveaza();
}

porneste();
