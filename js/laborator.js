// Laborator — the chemistry room.
//
// The game now has two "scenes": the clinic and the lab. A scene is just a layer
// of the page with its own picture, characters and buttons. Switching scenes means
// showing one layer and hiding the other; a CSS transition slides the lab in, so
// it feels like walking through a door. Everything else is shared: the counters
// at the top, the panels, the visit screen and the saved progress.

import { salveaza } from "./stare.js";
import { caz, numePacient, coada, pregatesteZiua, cheamaInca } from "./cazuri.js";
import { deschideVizita } from "./vizita.js";
import { el, $, asteapta, ICOANE, actualizeazaContoare } from "./ui.js";
import { alege, rng } from "./aleator.js";
import { ascunde, IESIRE_BULA } from "./miscare.js";

let ajutor = null;          // helpers lent by main.js: panou(), inchidePanou(), jurnal(), laIesire()
let svgIncarcat = false;
let bulaTimer = null;
const peBanc = new Set();   // samples already standing on the bench (only new ones drop in)

// where the day's samples stand on the bench, in % of the room picture
const LOCURI_BANC = [
  { left: 58.2, top: 48.5 },   // computed from the room's isometric formula:
  { left: 64.2, top: 52.3 },   // points (3.4 / 4.9 / 6.4, 1.35) on the bench top, z = 1.5
  { left: 70.2, top: 56.2 },
];
const LICHIDE = ["#a9a3ee", "#8fd0c0", "#f6c859", "#ff9fc6", "#9cc2ff", "#d9773a"];

const BUTOANE_LAB = [
  { id: "clinica", text: "Clinica", parte: "stanga", actiune: () => iesi() },
  { id: "probe", text: "Probe", parte: "stanga", actiune: () => probeDeAzi() },
  { id: "caiet", text: "Caietul de laborator", parte: "dreapta", actiune: () => ajutor.jurnal() },
];

export function initLaborator(helpers) {
  ajutor = helpers;
}

function spune(text, ms = 4200) {
  const b = $("#bula-lab");
  const nou = b.cloneNode(false);
  nou.hidden = false;
  nou.append(el("p", {}, text));
  b.replaceWith(nou);
  clearTimeout(bulaTimer);
  if (ms) bulaTimer = setTimeout(() => ascunde(nou, IESIRE_BULA), ms);
}

export const probeAsteapta = () => coada("laborator")?.coada.length || 0;

export async function deschideLaborator() {
  const lab = $("#lab");
  if (!svgIncarcat) {
    $("#camera-lab").innerHTML = await fetch("assets/laborator.svg").then((r) => r.text());
    svgIncarcat = true;
    deseneazaButoane();
    $("#muffy-lab").addEventListener("click", () => {
      const m = $("#muffy-lab");
      m.classList.remove("miau"); void m.offsetWidth; m.classList.add("miau");
      spune(alege([
        "Ochelarii de protecție întâi! 🥽",
        "Miau! Îmi place mirosul de laborator... mai puțin bromul. 🐾",
        "Chimia e ca LEGO: piese mici, construcții mari!",
        "Tu testezi, eu țin eprubetele. 🧪",
      ], Math.random), 2800);
    });
  }
  pregatesteZiua("laborator");
  deseneazaProbe();
  lab.hidden = false;
  lab.classList.remove("pleaca");
  void lab.offsetWidth;            // restart the slide-in transition
  lab.classList.add("intra");
  await asteapta(650);
  const n = probeAsteapta();
  spune(n
    ? `Bine ai venit în laborator! Pe banc ${n === 1 ? "te așteaptă o probă" : `te așteaptă ${n} probe`}. Atinge una ca s-o cercetăm.`
    : "Ai lămurit toate probele de chimie! 🎉", 6500);
}

async function iesi() {
  const lab = $("#lab");
  lab.classList.remove("intra");
  lab.classList.add("pleaca");
  await asteapta(450);
  lab.hidden = true;
  lab.classList.remove("pleaca");
  ajutor.laIesire?.();
}

function deseneazaButoane() {
  for (const parte of ["stanga", "dreapta"]) {
    const nav = $(`#lab-${parte}`);
    nav.replaceChildren();
    BUTOANE_LAB.filter((b) => b.parte === parte).forEach((b, i) => {
      const btn = el("button", { class: "buton-rotund", id: `bl-${b.id}` },
        el("span", { class: "cerc", html: ICOANE[b.id] }), b.text);
      btn.style.animationDelay = `${0.2 + i * 0.12}s`;
      btn.addEventListener("click", b.actiune);
      nav.append(btn);
    });
  }
}

// The samples waiting today stand on the bench as little flasks you can tap.
function deseneazaProbe() {
  const banc = $("#probe-banc");
  banc.replaceChildren();
  const lista = coada("laborator").coada;
  const acum = new Set();
  let noi = 0;
  lista.slice(0, LOCURI_BANC.length).forEach((item, i) => {
    const p = caz(item.id);
    const { nume } = numePacient(p);
    const b = el("button", { class: "proba-banc", "aria-label": `Proba ${i + 1}` },
      el("span", { class: "eticheta-proba" }, item.control ? "Control" : nume === "Muffy" ? "de la Muffy" : `de la ${nume}`),
      el("span", { class: "sticla", html: ICOANE.proba }));
    b.style.left = `${LOCURI_BANC[i].left}%`;
    b.style.top = `${LOCURI_BANC[i].top}%`;
    b.style.setProperty("--bob", `${-i * 0.7}s`);
    acum.add(item.id);
    if (peBanc.has(item.id)) b.classList.add("deja");     // was there before: no drop-in
    else b.style.setProperty("--i", noi++);
    b.querySelector(".sticla").style.setProperty("--lichid", alege(LICHIDE, rng(p.id)));
    b.addEventListener("click", () => incepe(item));
    banc.append(b);
  });
  peBanc.clear();
  acum.forEach((id) => peBanc.add(id));
  // badge on the "Probe" button
  const btn = $("#bl-probe");
  if (btn) {
    btn.querySelector(".insigna")?.remove();
    if (lista.length) btn.append(el("span", { class: "insigna" }, lista.length));
  }
}

function incepe(item) {
  ajutor.inchidePanou();
  deschideVizita(item, { laInchidere: dupaProba });
}

function dupaProba() {
  deseneazaProbe();
  actualizeazaContoare();
  ajutor.laIesire?.(true);
  const n = probeAsteapta();
  spune(n ? alege([
    "Bravo! Am pus o probă nouă pe banc. 🧪",
    "Încă una lămurită! Pe banc te așteaptă următoarea.",
    "Ești o chimistă pe cinste! Mai cercetăm una?",
  ], Math.random) : "Ai lămurit toate probele de chimie! 💜", 5000);
}

function probeDeAzi() {
  const lista = coada("laborator").coada;
  const carduri = lista.map((item, i) => {
    const p = caz(item.id);
    const { nume, detalii } = numePacient(p);
    const poza = el("div", { class: "poza proba-mica", html: ICOANE.proba });
    poza.style.setProperty("--lichid", alege(LICHIDE, rng(p.id)));
    return el("button", { class: "card-pacient", onclick: () => incepe(item) },
      poza,
      el("div", {},
        el("b", {}, `Proba ${i + 1}`),
        el("small", {}, nume === "Muffy" ? "de la Muffy" : `de la ${nume}${detalii ? `, ${detalii}` : ""}`),
        el("div", {},
          el("span", { class: "eticheta chimie" }, "Chimie"),
          item.control && " ",
          item.control && el("span", { class: "eticheta control" }, "Control"))));
  });
  const adu = () => {
    const p = cheamaInca(null, "laborator");
    if (p) { probeDeAzi(); deseneazaProbe(); }
    else spune("Ai lămurit toate probele de chimie! 🎉");
  };
  ajutor.panou("Probe",
    lista.length ? "Alege o probă. Când o lămurești, vine alta în locul ei." : null,
    lista.length
      ? el("div", { class: "pacienti" }, carduri)
      : el("div", { class: "gol" },
          el("p", {}, "Ai lămurit toate probele de chimie! 💜"),
          el("button", { class: "buton secundar", onclick: adu }, "Mai adu o probă")));
}

// From the journal: "Adu o probă de aici" opens the lab and starts that sample.
export async function probaDinCapitol(capId) {
  const p = cheamaInca(capId);
  if (!p) return false;
  salveaza();
  if ($("#lab").hidden) await deschideLaborator();
  deseneazaProbe();
  incepe(coada("laborator").coada[0]);
  return true;
}
