// Patient portraits, drawn with code ("procedural art").
//
// Instead of drawing 23 pictures by hand, every patient is the same small set of
// shapes (head, hair, eyes, clothes) with different settings. Changing one number
// changes the look, and a new patient costs one line in the list below.

import { hash } from "./aleator.js";

const PIELE = ["#f6d3b8", "#f1c6a3", "#e8b58f", "#d9a07a", "#f7dcc6"];
const PAR = { negru: "#2b2220", saten: "#5a3a28", castaniu: "#7a4a2e", roscat: "#b5532e", blond: "#e0b45e", grizonat: "#9b9a9f", alb: "#e9e7e4" };

// varsta: copil | tanar | adult | batran     par: style    culoare: hair colour
const ROSTER = {
  "Doamna Simona":  { varsta: "adult", par: "coc", culoare: "castaniu", haina: "#b5485d", piele: 1 },
  "Vlad":           { varsta: "tanar", par: "ciufulit", culoare: "castaniu", haina: "#4d79b8", piele: 1 },
  "Monica":         { varsta: "tanar", par: "lung", culoare: "blond", haina: "#a98bd6", piele: 4 },
  "Sofia":          { varsta: "copil", par: "codite", culoare: "castaniu", haina: "#f29bb4", piele: 4 },
  "Luca":           { varsta: "copil", par: "ciufulit", culoare: "saten", haina: "#d9534f", piele: 1 },
  "Tudor":          { varsta: "tanar", par: "scurt", culoare: "negru", haina: "#5aa37a", piele: 1 },
  "Ana":            { varsta: "tanar", par: "coada", culoare: "roscat", haina: "#4fb3a9", piele: 4 },
  "Andrei":         { varsta: "tanar", par: "scurt", culoare: "blond", haina: "#6fae5a", piele: 0 },
  "Bianca":         { varsta: "tanar", par: "coc", culoare: "negru", haina: "#f2a0b8", piele: 2 },
  "Mihai":          { varsta: "adult", par: "cret", culoare: "castaniu", haina: "#5d6b8a", piele: 1 },
  "Elisa":          { varsta: "tanar", par: "lung", culoare: "saten", haina: "#8fd0c0", piele: 0 },
  "Ioana":          { varsta: "adult", par: "coada", culoare: "saten", haina: "#f08a6c", piele: 2 },
  "Corina":         { varsta: "adult", par: "bob", culoare: "blond", haina: "#3f9e9a", piele: 0, ochelari: true },
  "Radu":           { varsta: "adult", par: "scurt", culoare: "negru", haina: "#e08a3c", piele: 2, barba: "tepi" },
  "Ștefan":         { varsta: "adult", par: "scurt", culoare: "castaniu", haina: "#7d93ad", piele: 1, barba: "plina" },
  "Cristina":       { varsta: "adult", par: "lung", culoare: "negru", haina: "#b3a0d9", piele: 1, ochelari: true },
  "Doamna Rodica":  { varsta: "adult", par: "bob", culoare: "roscat", haina: "#e0b340", piele: 0 },
  "Domnul Vasile":  { varsta: "batran", par: "scurt", culoare: "grizonat", haina: "#3e4f7a", piele: 2, barba: "mustata" },
  "Domnul Paul":    { varsta: "batran", par: "scurt", culoare: "grizonat", haina: "#7b8a4a", piele: 1, barba: "plina" },
  "Domnul Ion":     { varsta: "batran", par: "chel", culoare: "grizonat", haina: "#55555f", piele: 2, barba: "mustata" },
  "Domnul Petre":   { varsta: "batran", par: "chel", culoare: "alb", haina: "#8a6a4a", piele: 1, barba: "mustata", ochelari: true },
  "Doamna Elena":   { varsta: "batran", par: "bob", culoare: "grizonat", haina: "#8e5a8a", piele: 0, ochelari: true },
};

function profil(nume) {
  if (ROSTER[nume]) return ROSTER[nume];
  // someone new: build a stable look from the name
  const h = hash(nume);
  // Romanian first names tell us which hair fits: women's end in "a" (Irina, Doamna Lucia)
  const femeie = !nume.startsWith("Domnul") && (nume.startsWith("Doamna") || nume.endsWith("a"));
  const stiluri = femeie ? ["lung", "bob", "coada", "coc", "cret"] : ["scurt", "cret", "scurt", "ciufulit", "scurt"];
  const culori = Object.keys(PAR).slice(0, 5);
  return { varsta: "adult", par: stiluri[h % 5], culoare: culori[(h >> 3) % 5], haina: `hsl(${h % 360} 45% 62%)`, piele: (h >> 6) % 5 };
}

// stare: "ingrijorat" (worried, before the diagnosis) or "vesel" (happy, after)
export function portret(nume, stare = "ingrijorat") {
  const p = profil(nume);
  const piele = PIELE[p.piele] || PIELE[0];
  const par = PAR[p.culoare] || PAR.saten;
  const contur = 'stroke="#4a3f55" stroke-opacity="0.35" stroke-width="3"';
  const copil = p.varsta === "copil";
  const k = copil ? 0.88 : 1;            // children: a slightly smaller head
  const ty = copil ? 18 : 0;
  const spate = [], fata = [];

  switch (p.par) {
    case "lung":
      spate.push(`<path d="M46,96 C40,40 160,40 154,96 L160,178 C140,192 60,192 40,178 Z" fill="${par}" ${contur}/>`);
      fata.push(`<path d="M52,100 C50,48 150,48 148,100 C138,70 116,60 96,62 C80,64 62,76 52,100Z" fill="${par}" ${contur}/>`);
      break;
    case "bob":
      spate.push(`<path d="M44,100 C38,42 162,42 156,100 L158,140 C140,150 60,150 42,140 Z" fill="${par}" ${contur}/>`);
      fata.push(`<path d="M50,104 C48,50 152,50 150,104 C146,78 130,64 100,64 C78,64 60,74 50,104Z" fill="${par}" ${contur}/>`);
      break;
    case "coada":
      spate.push(`<path d="M140,70 C176,80 178,140 160,168 C150,140 150,110 136,92Z" fill="${par}" ${contur}/>`);
      fata.push(`<path d="M52,100 C48,46 152,46 148,100 C140,74 120,62 100,62 C80,62 60,74 52,100Z" fill="${par}" ${contur}/>`);
      break;
    case "coc":
      spate.push(`<circle cx="100" cy="42" r="22" fill="${par}" ${contur}/>`);
      fata.push(`<path d="M52,100 C48,48 152,48 148,100 C140,74 120,62 100,62 C80,62 60,74 52,100Z" fill="${par}" ${contur}/>`);
      break;
    case "codite":
      spate.push(`<circle cx="44" cy="110" r="20" fill="${par}" ${contur}/><circle cx="156" cy="110" r="20" fill="${par}" ${contur}/>`);
      fata.push(`<path d="M52,100 C48,46 152,46 148,100 C136,76 118,66 100,66 C82,66 64,76 52,100Z" fill="${par}" ${contur}/>`);
      break;
    case "cret": {
      const bucle = [];
      for (let i = 0; i < 9; i++) {
        const a = Math.PI * (0.95 + i * 0.1375);
        bucle.push(`<circle cx="${100 + Math.cos(a) * 50}" cy="${92 + Math.sin(a) * 46}" r="17" fill="${par}"/>`);
      }
      fata.push(`<g ${contur}>${bucle.join("")}</g>`);
      break;
    }
    case "ciufulit":
      fata.push(`<path d="M50,100 C44,44 156,44 150,100 L140,80 L130,92 L120,72 L108,88 L96,70 L84,88 L72,74 L64,92 Z" fill="${par}" ${contur}/>`);
      break;
    case "chel":
      fata.push(`<path d="M52,108 C50,92 54,84 60,80 L62,104Z M148,108 C150,92 146,84 140,80 L138,104Z" fill="${par}"/>`);
      break;
    default: // scurt
      fata.push(`<path d="M52,100 C48,48 152,48 148,100 C144,80 128,70 112,68 C96,74 70,74 52,100Z" fill="${par}" ${contur}/>`);
  }

  const gura = stare === "vesel"
    ? `<path d="M88,126 Q100,138 112,126" stroke="#7a3a40" stroke-width="3.5" fill="#e98b97" stroke-linecap="round"/>`
    : `<path d="M90,130 Q100,124 110,130" stroke="#7a3a40" stroke-width="3.5" fill="none" stroke-linecap="round"/>`;
  const sprancene = stare === "vesel"
    ? `<path d="M76,90 q8,-5 16,0 M108,90 q8,-5 16,0" stroke="#4a3328" stroke-width="3.5" fill="none" stroke-linecap="round"/>`
    : `<path d="M76,90 q8,-2 16,-5 M108,85 q8,3 16,5" stroke="#4a3328" stroke-width="3.5" fill="none" stroke-linecap="round"/>`;

  let barba = "", extra = "";
  if (p.barba === "mustata") extra += `<path d="M84,120 Q100,112 116,120 Q100,118 84,120Z" fill="${par}" stroke="${par}" stroke-width="5" stroke-linejoin="round"/>`;
  if (p.barba === "plina") barba += `<path d="M56,108 C58,150 80,160 100,160 C120,160 142,150 144,108 C136,130 120,136 100,136 C80,136 64,130 56,108Z" fill="${par}" opacity="0.95"/>`;
  if (p.barba === "tepi") barba += `<path d="M62,116 C66,146 84,154 100,154 C116,154 134,146 138,116" stroke="${par}" stroke-width="10" fill="none" opacity="0.35"/>`;
  if (p.ochelari) extra += `<g stroke="#3d3550" stroke-width="3" fill="#ffffff" fill-opacity="0.25"><circle cx="84" cy="104" r="12"/><circle cx="116" cy="104" r="12"/><path d="M96,104 L104,104" fill="none"/></g>`;
  const riduri = p.varsta === "batran" ? `<path d="M70,116 q4,4 8,4 M130,116 q-4,4 -8,4" stroke="#b07a62" stroke-width="2" fill="none" opacity="0.6"/>` : "";

  return `<svg viewBox="0 0 200 220" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <circle cx="100" cy="112" r="98" fill="#fff7ec"/>
  <g transform="translate(${100 - 100 * k} ${ty}) scale(${k})">
    ${spate.join("")}
    <path d="M28,232 C28,178 62,158 100,158 C138,158 172,178 172,232Z" fill="${p.haina}" ${contur}/>
    <path d="M86,148 L86,166 Q100,176 114,166 L114,148Z" fill="${piele}"/>
    <circle cx="52" cy="108" r="10" fill="${piele}" ${contur}/><circle cx="148" cy="108" r="10" fill="${piele}" ${contur}/>
    <ellipse cx="100" cy="104" rx="48" ry="52" fill="${piele}" ${contur}/>
    ${fata.join("")}
    ${riduri}
    <circle cx="84" cy="105" r="5.5" fill="#2e2430"/><circle cx="116" cy="105" r="5.5" fill="#2e2430"/>
    <circle cx="86" cy="103" r="1.8" fill="#fff"/><circle cx="118" cy="103" r="1.8" fill="#fff"/>
    ${sprancene}
    <ellipse cx="72" cy="122" rx="8" ry="5" fill="#f08a9a" opacity="0.35"/><ellipse cx="128" cy="122" rx="8" ry="5" fill="#f08a9a" opacity="0.35"/>
    ${barba}
    ${gura}
    ${extra}
  </g>
</svg>`;
}
