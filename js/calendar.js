// Calendarul cu abțibilduri: one month at a time, a sticker on every day Maria played.
//
// Rules from Theo: it fills up and never resets. So an empty day is just an empty
// square: no broken streaks, no sad messages.

import { s, salveaza } from "./stare.js";
import { azi } from "./aleator.js";
import { zile, INCEPUT } from "./zile.js";
import { el } from "./ui.js";
import { deschideCadoul } from "./cadou.js";

// ---------- special days ----------
// A golden sticker waits on these days, as a wrapped gift that opens on the day itself
// or any time after it. To add one, copy a line and change the date.
// `bilet` is Theo's note, his to write: one text per paragraph. While it is empty, only
// Muffy's line shows, so Maria never sees an unfinished text.
const ZILE_SPECIALE = {
  "2026-12-25": { titlu: "Un cadou pentru tine", muffy: "Abțibildul ăsta e auriu, pentru că e doar al tău. Și Theo ți-a lăsat un bilet! 🎄",
    bilet: ["Crăciun fericit, scumpa mea!", "Te iubesc din toată inima!"] },
};

// ---------- the drawings (64 × 64) ----------
const LINIE = `stroke-linejoin="round" stroke-linecap="round"`;
const DESENE = {
  labuta: `<g fill="#f2a0b0" stroke="#c96f80" stroke-width="2"><path d="M32 30c8 0 15 8 15 15 0 6-5 8-9 7-4-1-8-1-12 0-4 1-9-1-9-7 0-7 7-15 15-15z"/><ellipse cx="14" cy="29" rx="5" ry="7" transform="rotate(-25 14 29)"/><ellipse cx="25" cy="18" rx="5.5" ry="7.5" transform="rotate(-8 25 18)"/><ellipse cx="39" cy="18" rx="5.5" ry="7.5" transform="rotate(8 39 18)"/><ellipse cx="50" cy="29" rx="5" ry="7" transform="rotate(25 50 29)"/></g>`,
  bradut: `<path d="M28 48h8v8h-8z" fill="#a87a4f"/><path d="M32 9L18 27h6L13 39h7L9 50h46L44 39h7L40 27h6z" fill="#5fae78" stroke="#3b7d52" stroke-width="2"/><g><circle cx="27" cy="32" r="2.8" fill="#ee6f86"/><circle cx="38" cy="38" r="2.8" fill="#f6c859"/><circle cx="23" cy="45" r="2.8" fill="#9cc2ff"/><circle cx="43" cy="46" r="2.8" fill="#ee6f86"/><circle cx="32" cy="10" r="4" fill="#f6c859"/></g>`,
  inima: `<path d="M32 54C10 39 7 26 12 17c5-8 16-7 20 3 4-10 15-11 20-3 5 9 2 22-20 37z" fill="#ee6f86" stroke="#c94d65" stroke-width="2"/><path d="M17 25c0-5 3-8 7-8" fill="none" stroke="#fff" stroke-width="3" opacity=".75"/>`,
  eprubeta: `<g transform="rotate(18 32 32)"><path d="M24 10v34a8 8 0 0 0 16 0V10z" fill="#f5f4ff" stroke="#7a74c4" stroke-width="2"/><path d="M25 28h14v16a7 7 0 0 1-14 0z" fill="#a9a3ee"/><path d="M21 9h22" fill="none" stroke="#7a74c4" stroke-width="4"/><circle cx="30" cy="36" r="2" fill="#fff"/><circle cx="35" cy="43" r="1.6" fill="#fff"/></g>`,
  stea: `<path d="M32 8l7.2 15.3 16.8 2-12.4 11.5 3.3 16.6L32 45.2l-14.9 8.2 3.3-16.6L8 25.3l16.8-2z" fill="#f6c859" stroke="#c99a35" stroke-width="2"/><circle cx="27" cy="32" r="2" fill="#4a3f55"/><circle cx="37" cy="32" r="2" fill="#4a3f55"/><path d="M28.5 37c2 2.4 5 2.4 7 0" fill="none" stroke="#4a3f55" stroke-width="2"/>`,
  fulg: `<g fill="none" stroke="#6aa8d8" stroke-width="4"><path d="M32 9v46M12 20.5l40 23M52 20.5l-40 23"/><path d="M26 13l6 6 6-6M26 51l6-6 6 6M12 28l8-2-2-8M52 36l-8 2 2 8M12 36l8 2-2 8M52 28l-8-2 2-8" stroke-width="3"/></g>`,
  floare: `<g fill="#c9b6f2" stroke="#8d78c9" stroke-width="2"><circle cx="32" cy="17" r="9"/><circle cx="46.3" cy="27.4" r="9"/><circle cx="40.8" cy="44.1" r="9"/><circle cx="23.2" cy="44.1" r="9"/><circle cx="17.7" cy="27.4" r="9"/></g><circle cx="32" cy="32" r="8" fill="#f6c859" stroke="#c99a35" stroke-width="2"/>`,
  stetoscop: `<g fill="none" stroke="#4a9f8e" stroke-width="4"><path d="M16 11v13a11 11 0 0 0 22 0V11"/><path d="M27 35v7a10 10 0 0 0 20 0v-5"/></g><circle cx="47" cy="32" r="6" fill="#e9eef5" stroke="#7d8aa3" stroke-width="3"/>`,
  auriu: `<circle cx="32" cy="32" r="26" fill="#f6c859" stroke="#c99a35" stroke-width="2"/><circle cx="32" cy="32" r="21.5" fill="#ffe9a8" stroke="#e0ac3a" stroke-width="1.5" stroke-dasharray="1 4"/><path d="M32 14L22 27h4l-7 8h4l-7 8h32l-7-8h4l-7-8h4z" fill="#d9a22e" stroke="#a87718" stroke-width="1.8"/><path d="M29 43h6v6h-6z" fill="#a87718"/><path d="M32 9l1.7 3.5 3.8.5-2.8 2.7.7 3.8-3.4-1.8-3.4 1.8.7-3.8-2.8-2.7 3.8-.5z" fill="#fff6d6" stroke="#a87718" stroke-width="1"/>`,
  cadou: `<path d="M11 27h42v27H11z" fill="#ee6f86" stroke="#b84d66" stroke-width="2"/><path d="M8 18h48v10H8z" fill="#f58b9e" stroke="#b84d66" stroke-width="2"/><path d="M28 18h8v36h-8z" fill="#f6c859"/><path d="M32 18c-3-10-15-12-15-5 0 5 9 5 15 5zM32 18c3-10 15-12 15-5 0 5-9 5-15 5z" fill="#f6c859" stroke="#c99a35" stroke-width="2"/>`,
};
const NUME = {
  labuta: "o lăbuță", bradut: "un brăduț", inima: "o inimă", eprubeta: "o eprubetă",
  stea: "o steluță", fulg: "un fulg", floare: "o floare", stetoscop: "un stetoscop",
};

// A real sticker has a white edge around its shape. Trick: draw the same picture twice.
// The copy behind is painted all white with a thick outline (CSS, .contur), so it sticks
// out evenly on every side, whatever the shape is.
const abtibild = (fel) =>
  `<svg viewBox="0 0 64 64" aria-hidden="true" ${LINIE}><g class="contur">${DESENE[fel]}</g>${DESENE[fel]}</svg>`;

// ---------- words ----------
const LUNI = ["Ianuarie", "Februarie", "Martie", "Aprilie", "Mai", "Iunie", "Iulie", "August", "Septembrie", "Octombrie", "Noiembrie", "Decembrie"];
const ZILE = ["duminică", "luni", "marți", "miercuri", "joi", "vineri", "sâmbătă"];
const doua = (n) => String(n).padStart(2, "0");
const data = (zi) => new Date(`${zi}T12:00`);    // noon: safe from summer-time shifts
const numeZi = (zi) => `${ZILE[data(zi).getDay()]}, ${data(zi).getDate()} ${LUNI[data(zi).getMonth()].toLowerCase()}`;

// Romanian counting: 1 caz, 5 cazuri, 20 de cazuri, 101 cazuri
export function cate(n, unul, multe) {
  if (n === 1) return unul;
  return `${n} ${n % 100 >= 20 || (n && n % 100 === 0) ? "de " : ""}${multe}`;
}

// The memory of a day, as short lines.
function amintiri(z) {
  const total = z.clinica + z.laborator;
  if (!total) return [];
  return [
    z.clinica > 0 && `🩺 ${cate(z.clinica, "Un pacient", "pacienți")} în clinică`,
    z.laborator > 0 && `🧪 ${cate(z.laborator, "O probă", "probe")} în laborator`,
    z.prima > 0 && `⭐ ${cate(z.prima, "Un răspuns corect", "răspunsuri corecte")} din prima`,
    z.primulControl ? "💗 Primul tău control reușit!"
      : z.controale > 0 && `💗 ${cate(z.controale, "Un control reușit", "controale reușite")}`,
    ...(z.pachete || []).map((t) => `🎁 Un pachet terminat la „${t}”`),
  ].filter(Boolean);
}

// ---------- special days ----------
const deDeschis = (zi) => ZILE_SPECIALE[zi] && zi <= azi() && !zile()[zi]?.auriu;
export const cadouriDeDeschis = () => Object.keys(ZILE_SPECIALE).filter(deDeschis).length;

const arata = (zi) => deschideCadoul({
  abtibild: abtibild("auriu"), bilet: ZILE_SPECIALE[zi].bilet, buton: "Lipește abțibildul în calendar",
});
// For testing before the day: arataCadoul() in the console plays the scene, saves nothing.
window.arataCadoul = () => arata("2026-12-25");

// ---------- the panel ----------
let luna = null;       // the month on screen, "2026-12"
let aleasa = null;     // the day whose memory is shown

const lunaPlus = (l, n) => {
  const [an, m] = l.split("-").map(Number);
  const d = new Date(an, m - 1 + n, 1, 12);
  return `${d.getFullYear()}-${doua(d.getMonth() + 1)}`;
};

export function deschideCalendar({ panou, laSchimbare }) {
  const acum = azi();
  aleasa = acum < INCEPUT ? INCEPUT : acum;
  luna = aleasa.slice(0, 7);
  const cap = el("div", { class: "cal-cap" });
  const grila = el("div", { class: "cal-grila" });
  const fila = el("div", { class: "cal-fila" });

  // Arrows go from the first month with something in it to the last one (or today's).
  const cuCeva = [...Object.keys(zile()), ...Object.keys(ZILE_SPECIALE), aleasa].map((z) => z.slice(0, 7)).sort();
  const prima = cuCeva[0], ultima = cuCeva[cuCeva.length - 1];

  function deseneazaCap() {
    const [an, m] = luna.split("-").map(Number);
    const sageata = (n, semn, nume, oprit) => el("button", {
      class: "cal-sageata", "aria-label": nume, disabled: oprit,
      onclick: () => { luna = lunaPlus(luna, n); deseneazaCap(); deseneazaGrila(); },
    }, semn);
    const cateZile = Object.entries(zile()).filter(([zi, z]) => zi.startsWith(luna) && (z.abtibild || z.auriu)).length;
    cap.replaceChildren(
      sageata(-1, "‹", "Luna dinainte", luna <= prima),
      el("div", {}, el("b", {}, `${LUNI[m - 1]} ${an}`),
        el("small", {}, cateZile ? cate(cateZile, "Un abțibild", "abțibilduri") : "Loc pentru abțibilduri")),
      sageata(1, "›", "Luna următoare", luna >= ultima));
  }

  function deseneazaGrila() {
    const [an, m] = luna.split("-").map(Number);
    const cateAre = new Date(an, m, 0).getDate();               // day 0 of the next month = last day of this one
    const primaZi = INCEPUT.startsWith(luna) ? Number(INCEPUT.slice(8)) : 1;   // the first month starts on its first day
    const goale = (new Date(an, m - 1, primaZi).getDay() + 6) % 7;             // our week starts on Monday
    const patrate = [];
    for (let n = primaZi; n <= cateAre; n++) {
      const zi = `${luna}-${doua(n)}`;
      const z = zile()[zi];
      const fel = z?.auriu ? "auriu" : ZILE_SPECIALE[zi] ? "cadou" : z?.abtibild;
      const p = el("button", {
        class: ["cal-zi", zi === acum && "azi", zi === aleasa && "aleasa", zi > acum && "viitor", deDeschis(zi) && "asteapta"].filter(Boolean).join(" "),
        "data-zi": zi, "aria-label": numeZi(zi),
        disabled: !fel && zi !== acum,          // an empty day has nothing to tell
        onclick: () => alegeZi(zi),
      }, el("span", { class: "nr" }, n));
      if (fel) {
        const a = el("span", { class: `abtibild${z?.nou ? " nou" : ""}`, html: abtibild(fel) });
        a.style.setProperty("--rotire", `${((n * 37) % 17) - 8}deg`);   // each one a little crooked, always the same way
        p.append(a);
        if (z?.nou) { delete z.nou; salveaza(); }                        // pasted once, in front of her
      }
      patrate.push(p);
    }
    grila.replaceChildren(
      ...["L", "Ma", "Mi", "J", "V", "S", "D"].map((z) => el("span", { class: "cal-nume" }, z)),
      ...Array.from({ length: goale }, () => el("span")),
      ...patrate);
  }

  function alegeZi(zi) {
    aleasa = zi;
    if (deDeschis(zi)) {
      const toate = zile();
      // opening the gift does not need a solved case: it is a present
      toate[zi] = { clinica: 0, laborator: 0, prima: 0, controale: 0, pachete: [], ...toate[zi], auriu: true, nou: true };
      salveaza();
      laSchimbare?.();
      // saved first, then played: if the game closes halfway, the gift is still hers.
      // The calendar is redrawn when she comes back, so she sees the sticker being pasted.
      arata(zi).then(() => { deseneazaCap(); deseneazaGrila(); deseneazaFila(); });
      return;
    } else {
      grila.querySelector(".aleasa")?.classList.remove("aleasa");
      grila.querySelector(`[data-zi="${zi}"]`)?.classList.add("aleasa");
    }
    deseneazaFila();
  }

  function deseneazaFila() {
    const zi = aleasa, z = zile()[zi], special = ZILE_SPECIALE[zi];
    const linii = z ? amintiri(z) : [];
    const fel = z?.auriu ? "auriu" : special ? "cadou" : z?.abtibild;
    let text = null;
    if (special && zi > acum) text = `Un cadou! Se deschide pe ${data(zi).getDate()} ${LUNI[data(zi).getMonth()].toLowerCase()}. Eu nu m-am uitat înăuntru. Aproape deloc. 🐾`;
    else if (special && !z?.auriu) text = "E ziua! Atinge cadoul ca să-l deschizi. 🎁";
    else if (special) text = special.muffy;
    else if (z?.abtibild) text = zi === acum ? `Azi am lipit ${NUME[z.abtibild]}!` : `În ziua asta am lipit ${NUME[z.abtibild]}.`;
    else text = "Când rezolvi un caz azi, lipesc aici un abțibild. Sunt curioasă care o să fie!";
    fila.replaceChildren(
      el("div", {
        class: `cal-mare${deDeschis(zi) ? " apasa" : ""}`, html: fel ? abtibild(fel) : `<img src="assets/muffy.svg" alt="Muffy">`,
        onclick: deDeschis(zi) ? () => alegeZi(zi) : null,     // the big gift opens too, not only the small one
      }),
      el("h3", {}, special && z?.auriu ? special.titlu : numeZi(zi)),
      el("p", { class: "cal-muffy" }, text),
      ...(z?.auriu ? special?.bilet || [] : []).map((r) => el("p", { class: "cal-bilet" }, r)),
      z?.auriu && special ? el("button", { class: "buton secundar", onclick: () => arata(zi) }, "Deschide din nou") : "",
      linii.length ? el("ul", {}, linii.map((l) => el("li", {}, l))) : "");
  }

  deseneazaCap();
  deseneazaGrila();
  deseneazaFila();
  panou("Calendarul cu abțibilduri", "Un abțibild pentru fiecare zi în care ai lucrat. Atinge o zi ca să vezi ce ai făcut atunci.",
    el("div", { class: "calendar" }, el("div", {}, cap, grila), fila));
}
