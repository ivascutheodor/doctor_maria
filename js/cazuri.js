// The case bank ("banca de cazuri") and how today's patients are chosen.
//
// The cases live in probleme/*.json and are loaded when the game starts, so the
// game never needs to change when a case is fixed or added: only the JSON does.

import { rng, alege, azi, plusZile } from "./aleator.js";
import { s, salveaza } from "./stare.js";
import { zile, noteazaCaz } from "./zile.js";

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

// Two rooms, one bank. The clinic gets the biology chapters as patients, the lab
// gets the chemistry chapters as samples. Each room has its own queue and its own
// short history, but counters, packs and rewards are shared.
// There is NO daily limit (Theo, 2026-12-20): a few cases wait in each room, and
// every time one is solved a new one takes its place, for as long as Maria wants.
// `inAsteptare` is only how many wait at once, so the room doesn't feel crowded.
export const LOCURI = {
  clinica: { materie: "biologie", cheie: "zi", istoric: "istoric", inAsteptare: 3 },
  laborator: { materie: "chimie", cheie: "lab", istoric: "istoricLab", inAsteptare: 3 },
};
export const locCaz = (p) => (p.materie === "chimie" ? "laborator" : "clinica");
export const coada = (loc) => s()[LOCURI[loc].cheie];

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

// ids waiting in either room, so a case can never sit in both queues
function inCozi() {
  return new Set([...(s().zi?.coada || []), ...(s().lab?.coada || [])].map((x) => x.id));
}

function candidati(capId, loc) {
  const inCoada = inCozi();
  const lista = [];
  for (const cap of banca.capitole) {
    if (capId && cap.chapter_id !== capId) continue;
    if (cap.materie !== LOCURI[loc].materie) continue;
    for (const p of deblocate(cap)) if (!rezolvat(p.id) && !inCoada.has(p.id)) lista.push(p);
  }
  return lista;
}

function controaleScadente(loc) {
  const zi = azi();
  const inCoada = inCozi();
  return Object.entries(s().cazuri)
    .filter(([id, c]) => c.control && !c.control.facut && c.control.scadent <= zi && caz(id) && !inCoada.has(id) &&
      caz(id).materie === LOCURI[loc].materie)
    .map(([id]) => caz(id));
}

function pacientiAzi(loc) {
  const z = coada(loc);
  return new Set([...z.coada, ...z.facute].map((x) => caz(x.id)).filter(Boolean).map((p) => numePacient(p).nume));
}

// Each rule is a filter. If no case passes all of them, we drop rules from the end
// (the least important first) until something is left. This is a common trick in
// games: "hard" rules that must hold and "soft" rules that are nice to have.
function reguli(capId, loc) {
  const ist = s()[LOCURI[loc].istoric];
  const ult = ist[ist.length - 1];
  const pen = ist[ist.length - 2];
  const azi_ = pacientiAzi(loc);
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

function filtreaza(lista, capId, loc) {
  const r = reguli(capId, loc);
  for (let n = r.length; n >= 0; n--) {
    const ok = lista.filter((p) => r.slice(0, n).every((f) => f(p)));
    if (ok.length) return ok;
  }
  return lista;
}

function alegeCaz(r, capId, loc) {
  const pool = filtreaza(candidati(capId, loc), capId, loc);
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
  const k = LOCURI[locCaz(p)].istoric;
  const ist = (s()[k] ||= []);
  ist.push({ id: p.id, capitol: p.capitol, format: p.format, subtema: p.subtema, dificultate: p.dificultate, multiplu: eMultiplu(p), grupat: eGrupat(p) });
  s()[k] = ist.slice(-8);
}

function adaugaInCoada(r, capId, loc) {
  const z = coada(loc);
  // at most one check-up ("control") waiting at a time, never first in line
  const areControl = z.coada.some((x) => x.control);
  if (!capId && !areControl && z.coada.length >= 1) {
    const ctl = filtreaza(controaleScadente(loc), null, loc);
    if (ctl.length) {
      const p = alege(ctl, r);
      z.coada.push({ id: p.id, control: true });
      noteazaIstoric(p);
      return p;
    }
  }
  const p = alegeCaz(r, capId, loc);
  if (!p) return null;
  z.coada.push({ id: p.id, control: false });
  noteazaIstoric(p);
  return p;
}

// Called at every launch, once per room, and again after every solved case, so the
// room is always full. The ones not seen yesterday keep waiting (no one leaves angry).
export function pregatesteZiua(loc = "clinica") {
  const st = s();
  const L = LOCURI[loc];
  const zi = azi();
  const potrivit = (x) => caz(x.id) && caz(x.id).materie === L.materie;
  if (!st[L.cheie] || st[L.cheie].data !== zi) {
    const ramase = (st[L.cheie]?.coada || []).filter((x) => potrivit(x) && (!rezolvat(x.id) || x.control));
    st[L.cheie] = { data: zi, coada: ramase.slice(0, L.inAsteptare), facute: [] };
  }
  // older saves had chemistry patients in the clinic: they now wait in the lab instead
  st[L.cheie].coada = st[L.cheie].coada.filter(potrivit);
  // the seed includes how many were done today, so a reload gives the same next case
  const r = rng(`${zi}:${loc === "clinica" ? "zi" : "lab"}:${st[L.cheie].facute.length}`);
  while (st[L.cheie].coada.length < L.inAsteptare) {
    if (!adaugaInCoada(r, null, loc)) break;
  }
  salveaza();
  return st[L.cheie];
}

// "Mai cheamă un pacient" / "Mai adu o probă": one extra case, optionally from a
// chosen chapter (the chapter decides the room).
export function cheamaInca(capId = null, loc = "clinica") {
  if (capId) loc = capitol(capId)?.materie === "chimie" ? "laborator" : "clinica";
  const z = coada(loc);
  const r = rng(`${z.data}:${loc === "clinica" ? "extra" : "extra-lab"}:${z.coada.length + z.facute.length}:${capId}`);
  const p = adaugaInCoada(r, capId, loc);
  if (p && capId) {
    // put the chosen chapter's patient first in line
    const i = z.coada.findIndex((x) => x.id === p.id);
    z.coada.unshift(...z.coada.splice(i, 1));
  }
  salveaza();
  return p;
}

// ---------- results and rewards ----------

// Theo 2026-12-21: bănuți only when Maria finds the answer herself.
// Once Muffy has shown the answer ("cuAjutor") the case pays nothing.
export const RECOMPENSE = { prima: 10, aDoua: 5, cuAjutor: 0, controlBanuti: 5, controlRatat: 2, controlCuAjutor: 0 };

// rezultat: "prima" (right on the first try), "aDoua" (right on the retry) or "cuAjutor"
export function inregistreaza(p, rezultat, eControl) {
  const st = s();
  const c = info(p.id);
  const zi = azi();
  const castig = { banuti: 0, inimioare: 0, pacheteNoi: [], abtibild: false };
  zile();   // an older save builds its calendar now, before this case is added to it
  const controlReusit = eControl && rezultat === "prima";
  const primulControl = controlReusit && !Object.values(st.cazuri).some((x) => x.control?.facut);

  if (eControl) {
    if (rezultat === "prima") {
      c.control = { ...c.control, facut: true };
      castig.banuti = RECOMPENSE.controlBanuti;
      castig.inimioare = 1;
    } else {
      c.control = { scadent: plusZile(zi, 3), facut: false };
      castig.banuti = rezultat === "aDoua" ? RECOMPENSE.controlRatat : RECOMPENSE.controlCuAjutor;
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

  castig.abtibild = noteazaCaz({
    loc: locCaz(p), prima: rezultat === "prima", control: controlReusit, primulControl,
    pachete: castig.pacheteNoi.map((x) => x.titlu),
  });
  st.banuti += castig.banuti;
  st.inimioare += castig.inimioare;
  const z = coada(locCaz(p));
  const i = z.coada.findIndex((x) => x.id === p.id);
  if (i >= 0) z.facute.push(...z.coada.splice(i, 1));
  pregatesteZiua(locCaz(p));   // no limit: a new case comes in at once
  return castig;
}
