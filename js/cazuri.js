// The case bank ("banca de cazuri") and how today's patients are chosen.
//
// The cases live in probleme/*.json and are loaded when the game starts, so the
// game never needs to change when a case is fixed or added: only the JSON does.

import { rng, alege, azi, plusZile } from "./aleator.js";
import { s, salveaza } from "./stare.js";

export const CAPITOLE = [
  "bio_01_alcatuirea_corpului_uman",
  "bio_02_sistemul_nervos",
  "bio_03_analizatorii",
  "bio_04_glandele_endocrine",
  "bio_05_miscarea",
  "bio_06_digestia_si_absorbtia",
  "chim_00_introducere",
  "chim_01_alcani",
  "chim_02_alchene",
  "chim_03_alchine",
  "chim_04_alcadiene",
];

export const PACIENTI_PE_ZI = 3;
const banca = { capitole: [], dupaId: new Map() };

// A case is usable only if it has a question, options and correct answers that exist.
function valid(p) {
  return p && p.id && p.enunt && p.variante && Array.isArray(p.corecte) &&
    Object.keys(p.variante).length >= 2 && p.corecte.length > 0 &&
    p.corecte.every((l) => l in p.variante);
}

// Chemistry: "CH3–CH2" becomes "CH₃–CH₂" (digits right after an element or ")" go low).
const MIC = "₀₁₂₃₄₅₆₇₈₉", SUS = "⁰¹²³⁴⁵⁶⁷⁸⁹";
// Ions get raised charges in every subject (Fe3+ -> Fe³⁺); only chemistry lowers digits.
export function indici(text, chimie) {
  if (typeof text !== "string") return text;
  text = text.replace(/([A-Z][a-z]?)(\d*)\+/g, (_, a, n) => a + [...n].map((d) => SUS[d]).join("") + "⁺");
  return chimie ? text.replace(/([A-Z][a-z]?|\))(\d+)/g, (_, a, n) => a + [...n].map((d) => MIC[d]).join("")) : text;
}
function formule(p, chimie) {
  const f = (t) => indici(t, chimie);
  for (const k of ["plangere", "enunt", "explicatie_muffy"]) p[k] = f(p[k]);
  for (const l in p.variante) p.variante[l] = f(p.variante[l]);
  for (const n in p.afirmatii || {}) p.afirmatii[n] = f(p.afirmatii[n]);
  for (const x of [...(p.indicii || []), ...(p.investigatii || [])]) x.text = f(x.text);
  if (p.document) p.document.text = f(p.document.text);
}

export async function incarcaBanca() {
  const rezultate = await Promise.all(CAPITOLE.map(async (id) => {
    try {
      const r = await fetch(`probleme/${id}.json`);
      if (!r.ok) throw new Error(r.status);
      return await r.json();
    } catch (e) {
      console.warn("Capitol lipsă:", id, e);
      return null;
    }
  }));
  banca.capitole = [];
  banca.dupaId.clear();
  for (const c of rezultate.filter(Boolean)) {
    const probleme = c.probleme.filter(valid);
    probleme.forEach((p, i) => {
      p.capitol = c.chapter_id;
      p.materie = c.materie;
      if (!p.pachet) p.pachet = Math.floor(i / 10) + 1;
      formule(p, c.materie === "chimie");
      banca.dupaId.set(p.id, p);
    });
    banca.capitole.push({ ...c, probleme, nrPachete: Math.max(1, ...probleme.map((p) => p.pachet)) });
  }
  return banca.capitole;
}

export const capitole = () => banca.capitole;
export const caz = (id) => banca.dupaId.get(id);
export const capitol = (id) => banca.capitole.find((c) => c.chapter_id === id);

// "Fratele, 20 de ani" -> name "Fratele", details "20 de ani"
export function numePacient(p) {
  const [nume, ...rest] = p.pacient.split(",");
  return { nume: nume.trim(), detalii: rest.join(",").trim() };
}

export function eGrupat(p) {
  return p.tip === "grupat" && p.afirmatii && Object.keys(p.afirmatii).length > 0;
}

// several letters to tick (older bank format); grupat and simplu have one letter
export function eMultiplu(p) {
  return !eGrupat(p) && (p.tip === "multiplu" || p.corecte.length > 1);
}

// ---------- progress per chapter ----------

const info = (id) => (s().cazuri[id] ||= {});
export const rezolvat = (id) => !!(s().cazuri[id] && s().cazuri[id].rezolvat);

export function pacheteDeblocate(cap) {
  const st = (s().capitole[cap.chapter_id] ||= { pachete: 1 });
  return Math.min(st.pachete, cap.nrPachete);
}

export function deblocate(cap) {
  const n = pacheteDeblocate(cap);
  return cap.probleme.filter((p) => p.pachet <= n);
}

// The book counter: first-try correct / unlocked, e.g. 7/20.
export function contor(cap) {
  const d = deblocate(cap);
  return { corecte: d.filter((p) => s().cazuri[p.id]?.prima === true).length, total: d.length };
}

// Progress inside the newest unlocked pack, e.g. 4 of 10 solved.
export function pachetCurent(cap) {
  const n = pacheteDeblocate(cap);
  const din = cap.probleme.filter((p) => p.pachet === n);
  return { nr: n, rezolvate: din.filter((p) => rezolvat(p.id)).length, total: din.length, ultimul: n >= cap.nrPachete };
}

// When every unlocked case is solved, open the next pack of 10.
function verificaPachete(cap) {
  const noi = [];
  const st = (s().capitole[cap.chapter_id] ||= { pachete: 1 });
  while (st.pachete < cap.nrPachete && deblocate(cap).every((p) => rezolvat(p.id))) {
    st.pachete++;
    noi.push(st.pachete);
  }
  return noi;
}

// ---------- choosing patients without a noticeable pattern ----------

function candidati(capId) {
  const inCoada = new Set((s().zi?.coada || []).map((x) => x.id));
  const lista = [];
  for (const cap of banca.capitole) {
    if (capId && cap.chapter_id !== capId) continue;
    for (const p of deblocate(cap)) if (!rezolvat(p.id) && !inCoada.has(p.id)) lista.push(p);
  }
  return lista;
}

function controaleScadente() {
  const zi = azi();
  const inCoada = new Set((s().zi?.coada || []).map((x) => x.id));
  return Object.entries(s().cazuri)
    .filter(([id, c]) => c.control && !c.control.facut && c.control.scadent <= zi && caz(id) && !inCoada.has(id))
    .map(([id]) => caz(id));
}

function pacientiAzi() {
  const z = s().zi;
  return new Set([...z.coada, ...z.facute].map((x) => caz(x.id)).filter(Boolean).map((p) => numePacient(p).nume));
}

// Each rule is a filter. If no case passes all of them, we drop rules from the end
// (the least important first) until something is left. This is a common trick in
// games: "hard" rules that must hold and "soft" rules that are nice to have.
function reguli(capId) {
  const ist = s().istoric;
  const ult = ist[ist.length - 1];
  const pen = ist[ist.length - 2];
  const azi_ = pacientiAzi();
  return [
    (p) => !azi_.has(numePacient(p).nume),
    (p) => !ult || p.format !== ult.format,
    (p) => !ult || p.subtema !== ult.subtema,
    (p) => capId || !(ult && pen && ult.capitol === p.capitol && pen.capitol === p.capitol),
    (p) => p.format !== "alege_investigatia" || !ist.slice(-4).some((h) => h.format === "alege_investigatia"),
    (p) => !(p.dificultate === 3 && ult && ult.dificultate === 3),
    (p) => !(eMultiplu(p) && ist.slice(-2).length === 2 && ist.slice(-2).every((h) => h.multiplu)),
    (p) => !(eGrupat(p) && ist.slice(-2).length === 2 && ist.slice(-2).every((h) => h.grupat)),
  ];
}

function filtreaza(lista, capId) {
  const r = reguli(capId);
  for (let n = r.length; n >= 0; n--) {
    const ok = lista.filter((p) => r.slice(0, n).every((f) => f(p)));
    if (ok.length) return ok;
  }
  return lista;
}

function alegeCaz(r, capId) {
  const pool = filtreaza(candidati(capId), capId);
  if (!pool.length) return null;
  // first the subject (biology and chemistry equally often), then a chapter
  // (so small chapters come up as often as big ones), then a case
  const materii = [...new Set(pool.map((p) => p.materie))];
  const m = alege(materii, r);
  const caps = [...new Set(pool.filter((p) => p.materie === m).map((p) => p.capitol))];
  const c = alege(caps, r);
  const dinCap = pool.filter((p) => p.capitol === c);
  const minPachet = Math.min(...dinCap.map((p) => p.pachet));
  return alege(dinCap.filter((p) => p.pachet === minPachet), r);
}

function noteazaIstoric(p) {
  s().istoric.push({ id: p.id, capitol: p.capitol, format: p.format, subtema: p.subtema, dificultate: p.dificultate, multiplu: eMultiplu(p), grupat: eGrupat(p) });
  s().istoric = s().istoric.slice(-8);
}

function adaugaInCoada(r, capId = null) {
  const z = s().zi;
  // at most one check-up ("control") a day, never as the very first patient
  const areControl = [...z.coada, ...z.facute].some((x) => x.control);
  if (!capId && !areControl && z.coada.length + z.facute.length >= 1) {
    const ctl = filtreaza(controaleScadente(), null);
    if (ctl.length) {
      const p = alege(ctl, r);
      z.coada.push({ id: p.id, control: true });
      noteazaIstoric(p);
      return p;
    }
  }
  const p = alegeCaz(r, capId);
  if (!p) return null;
  z.coada.push({ id: p.id, control: false });
  noteazaIstoric(p);
  return p;
}

// Called at every launch. A new day brings new patients; patients that were not
// seen yesterday keep waiting (no one leaves angry).
export function pregatesteZiua() {
  const st = s();
  const zi = azi();
  if (!st.zi || st.zi.data !== zi) {
    const ramase = (st.zi?.coada || []).filter((x) => caz(x.id) && !rezolvat(x.id) || x.control);
    st.zi = { data: zi, coada: ramase.slice(0, PACIENTI_PE_ZI), facute: [] };
  }
  st.zi.coada = st.zi.coada.filter((x) => caz(x.id));
  const r = rng(`${zi}:zi`);
  while (st.zi.coada.length + st.zi.facute.length < PACIENTI_PE_ZI) {
    if (!adaugaInCoada(r)) break;
  }
  salveaza();
  return st.zi;
}

// "Mai cheamă un pacient": one extra patient, optionally from a chosen chapter.
export function cheamaInca(capId = null) {
  const z = s().zi;
  const r = rng(`${z.data}:extra:${z.coada.length + z.facute.length}:${capId}`);
  const p = adaugaInCoada(r, capId);
  if (p && capId) {
    // put the chosen chapter's patient first in line
    const i = z.coada.findIndex((x) => x.id === p.id);
    z.coada.unshift(...z.coada.splice(i, 1));
  }
  salveaza();
  return p;
}

// ---------- results and rewards ----------

export const RECOMPENSE = { prima: 10, aDoua: 5, cuAjutor: 3, controlBanuti: 5, controlRatat: 2 };

// rezultat: "prima" (right on the first try), "aDoua" (right on the retry) or "cuAjutor"
export function inregistreaza(p, rezultat, eControl) {
  const st = s();
  const c = info(p.id);
  const zi = azi();
  const castig = { banuti: 0, inimioare: 0, pacheteNoi: [] };

  if (eControl) {
    if (rezultat === "prima") {
      c.control = { ...c.control, facut: true };
      castig.banuti = RECOMPENSE.controlBanuti;
      castig.inimioare = 1;
    } else {
      c.control = { scadent: plusZile(zi, 3), facut: false };
      castig.banuti = RECOMPENSE.controlRatat;
    }
  } else {
    if (c.prima === undefined) c.prima = rezultat === "prima";
    c.rezolvat = true;
    c.cand = zi;
    castig.banuti = RECOMPENSE[rezultat];
    if (rezultat !== "prima") c.control = { scadent: plusZile(zi, 2), facut: false };
    const cap = capitol(p.capitol);
    castig.pacheteNoi = verificaPachete(cap).map((nr) => ({ titlu: cap.titlu, nr }));
  }

  st.banuti += castig.banuti;
  st.inimioare += castig.inimioare;
  const z = st.zi;
  const i = z.coada.findIndex((x) => x.id === p.id);
  if (i >= 0) z.facute.push(...z.coada.splice(i, 1));
  salveaza();
  return castig;
}
