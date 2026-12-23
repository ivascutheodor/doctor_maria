// One patient visit: complaint → examination → diagnosis → Muffy explains → reward.
//
// The visit is a small "state machine": it is always in exactly one step
// (examinare, intrebare, rezultat), and each tap moves it forward. Writing it this
// way keeps the rules simple: in each step only that step's buttons do anything.

import { caz, capitol, numePacient, eMultiplu, eGrupat, inregistreaza, coada, locCaz } from "./cazuri.js";
import { rng, amesteca, alege, azi } from "./aleator.js";
import { portret } from "./pacienti.js";
import { el, $, ICOANE, UNELTE, icoanaUnealta, actualizeazaContoare, zboaraCastig, toast } from "./ui.js";
import { ascunde, anim, schimba, scutura, confetti, USOR } from "./miscare.js";

const INTRO = {
  consultatie_rapida: "Hai să vedem ce putem afla. Folosește unealta de mai jos!",
  alege_investigatia: "Ce investigație alegem? Una singură ne ajută cu adevărat.",
  dosarul_pacientului: "A adus un document. Citește-l cu atenție!",
  intrebarea_pacientului: "Ce întrebare bună! Tu ce zici?",
  muffy_a_gresit: "Hmm, cred că m-am cam încurcat... Mă corectezi tu?",
  pune_in_ordine: "Aici contează ordinea. Pas cu pas!",
  laboratorul: "La treabă în laborator! Ia o foaie și un creion dacă ai nevoie.",
};
// In the lab the same visit becomes a sample on the bench: same steps, other words.
const INTRO_LAB = {
  proba_necunoscuta: "O probă misterioasă! Ce test ne spune ce e în ea?",
  experiment_ratat: "Ceva n-a mers cum trebuia. Hai să aflăm de ce!",
  eticheta_gresita: "Eticheta asta nu-mi inspiră încredere... Verificăm?",
  caietul_lui_muffy: "Am scris în caiet, dar parcă m-am cam grăbit. Mă verifici?",
  cantarul: "Aici vorbesc cifrele. Ia o foaie și un creion!",
  reteta: "Contează ordinea pașilor. Pas cu pas!",
  comanda: "Avem o comandă! Ce substanță ne trebuie?",
  alege_investigatia: "Ce test facem? Unul singur ne lămurește.",
  dosarul_pacientului: "Citește cu atenție ce scrie aici!",
};
const CUVINTE = {
  clinica: {
    inapoi: "‹ Înapoi în clinică", examinare: "Examinare", alege: "Alege o investigație",
    document: "Documentul pacientului", intrebare: "Diagnosticul", urmatorul: "Următorul pacient ›",
    inchide: "Înapoi în clinică", util: "Exact asta ne trebuia! Acum putem pune diagnosticul.",
    control: (n) => `${n} a revenit la control. Îți amintești cazul?`,
  },
  laborator: {
    inapoi: "‹ Înapoi în laborator", examinare: "Teste", alege: "Alege un test",
    document: "Pe masa de lucru", intrebare: "Concluzia", urmatorul: "Următoarea probă ›",
    inchide: "Înapoi în laborator", util: "Exact testul de care aveam nevoie! Acum putem trage concluzia.",
    control: () => "Proba asta ne-a mai dat bătăi de cap. O lămurim acum?",
  },
};
const LICHIDE = ["#a9a3ee", "#8fd0c0", "#f6c859", "#ff9fc6", "#9cc2ff", "#d9773a"];

const BRAVO = [
  "Bravo, Dr. Maria! 🎉",
  "Exact! Ai ochi de doctor adevărat.",
  "Perfect! Sunt tare mândră de tine. 🐾",
  "Da! Pacientul e pe mâini bune.",
];
const BRAVO_A_DOUA = ["Asta e! Ai reușit. 💛", "Gata, ai prins-o! Bravo! 🐾"];
const CU_AJUTOR = "Nu-i nimic, așa se învață. Data viitoare o știi sigur! 💛";

const laIesire = {};   // what to do when a visit closes, per room (refresh that room)

export function deschideVizita(item, { laInchidere, urmator = false } = {}) {
  const p = caz(item.id);
  if (!p) return;
  const loc = locCaz(p);
  const lab = loc === "laborator";
  const T = CUVINTE[loc];
  if (laInchidere) laIesire[loc] = laInchidere;
  const cap = capitol(p.capitol);
  const { nume, detalii } = numePacient(p);
  const r = rng(`${azi()}:${p.id}`);
  const multiplu = eMultiplu(p);
  const inchide = () => inchideVizita(loc);

  const radacina = $("#vizita");
  radacina.replaceChildren();
  radacina.hidden = false;
  radacina.classList.toggle("in-lab", lab);
  radacina.classList.toggle("urmator", urmator);   // next patient: keep the screen, swap the people

  // ----- left column: the patient (or, in the lab, the sample) and Muffy -----
  const poza = el("div", { class: "poza", html: lab ? ICOANE.proba : portret(nume, "ingrijorat") });
  if (lab) poza.style.setProperty("--lichid", alege(LICHIDE, rng(p.id)));
  const plangere = el("div", { class: "plangere" }, p.plangere);
  const bulaMuffy = el("div", { class: "bula" }, el("p"));
  // Muffy's bubble is replaced (not edited) each time she talks, so its pop-in animation replays
  let bulaMuffyRef = bulaMuffy;

  radacina.append(
    el("header", {},
      el("button", { class: "buton secundar", onclick: inchide }, T.inapoi),
      el("span", { class: `eticheta ${p.materie}` }, cap.titlu),
      item.control && el("span", { class: "eticheta control" }, "Control"),
    ),
    el("div", { class: "stanga" },
      poza,
      el("h2", {}, lab ? (nume === "Muffy" ? "Proba lui Muffy" : `Proba adusă de ${nume}`) : nume),
      detalii && el("p", { class: "detalii" }, detalii),
      plangere,
      el("div", { class: "asistenta" }, el("img", { src: lab ? "assets/muffy_lab.svg" : "assets/muffy.svg", alt: "Muffy" }), bulaMuffy),
    ),
  );
  const fisa = el("div", { class: "fisa" });
  radacina.append(fisa);

  // Muffy reacts with her whole body: "hop" (happy) or "hmm" (thinking)
  const imgMuffy = radacina.querySelector(".asistenta img");
  function reactie(cls) {
    imgMuffy.classList.remove("hop", "hmm");
    void imgMuffy.offsetWidth;
    imgMuffy.classList.add(cls);
  }
  function muffy(text) {
    const nou = el("div", { class: "bula" }, el("p", {}, text));
    bulaMuffyRef.replaceWith(nou);
    bulaMuffyRef = nou;
  }
  function adauga(sectiune, deruleaza = true, dupaMs = 0) {
    fisa.append(sectiune);
    if (!deruleaza) return;
    // scroll the card just enough to show the new part, without hiding what came
    // before more than needed (scrollIntoView would also scroll the whole screen).
    // dupaMs: wait a moment first, so what just happened on screen can be seen.
    const ruleaza = dupaMs ? (f) => setTimeout(f, dupaMs) : requestAnimationFrame;
    ruleaza(() => {
      const sus = sectiune.getBoundingClientRect().top - fisa.getBoundingClientRect().top;
      const jos = sus + sectiune.offsetHeight;
      if (jos > fisa.clientHeight) {
        fisa.scrollTo({ top: fisa.scrollTop + Math.min(sus - 16, jos - fisa.clientHeight + 24), behavior: "smooth" });
      }
    });
  }

  muffy(item.control ? T.control(nume) : (lab && INTRO_LAB[p.format]) || INTRO[p.format] || "Hai să vedem!");

  // ----- step 1: what the patient brought -----
  if (p.document) {
    fisa.append(el("section", {},
      el("h3", {}, T.document),
      el("div", { class: "document" }, el("span", { class: "tip" }, p.document.tip), p.document.text),
    ));
  }

  // ----- step 2: examination -----
  if (p.format === "alege_investigatia" && p.investigatii?.length) {
    const sec = el("section", {}, el("h3", {}, T.alege));
    const unelte = el("div", { class: "unelte" });
    const rezultate = el("div");
    for (const inv of amesteca(p.investigatii, r)) {
      const b = el("button", { class: "unealta", html: icoanaUnealta(inv.unealta) });
      b.append(UNELTE[inv.unealta] || inv.unealta);
      b.addEventListener("click", () => {
        if (b.disabled) return;
        b.disabled = true;
        if (inv.util) {
          unelte.querySelectorAll("button").forEach((x) => (x.disabled = true));
          b.classList.add("folosita");
          rezultate.append(el("div", { class: "indiciu", html: icoanaUnealta(inv.unealta) }, el("span", {}, inv.text)));
          muffy(T.util);
          intrebare();
        } else {
          b.classList.add("neutila");
          rezultate.append(el("div", { class: "indiciu neutil", html: icoanaUnealta(inv.unealta) }, el("span", {}, inv.text)));
          muffy("Hmm, asta nu ne ajută prea mult aici. Mai încearcă!");
          reactie("hmm");
        }
      });
      unelte.append(b);
    }
    sec.append(unelte, rezultate);
    adauga(sec);
  } else if (p.indicii?.length) {
    const sec = el("section", {}, el("h3", {}, T.examinare));
    const unelte = el("div", { class: "unelte" });
    const rezultate = el("div");
    let ramase = p.indicii.length;
    for (const ind of p.indicii) {
      const b = el("button", { class: "unealta", html: icoanaUnealta(ind.unealta) });
      b.append(UNELTE[ind.unealta] || ind.unealta);
      b.addEventListener("click", () => {
        if (b.disabled) return;
        b.disabled = true;
        b.classList.add("folosita");
        rezultate.append(el("div", { class: "indiciu", html: icoanaUnealta(ind.unealta) }, el("span", {}, ind.text)));
        if (--ramase === 0) intrebare();
      });
      unelte.append(b);
    }
    sec.append(unelte, rezultate);
    adauga(sec);
  } else {
    intrebare(false);   // nothing to examine: the question is there from the start
  }

  // ----- step 3: the question -----
  function intrebare(deruleaza = true) {
    // shuffle the options, then give them new letters A, B, C... in the new order.
    // Complement grupat is the exception: its A–E are a fixed code (A = 1, 2, 3;
    // B = 1, 3; ...), exactly like on the exam, so nothing is shuffled there.
    const grupat = eGrupat(p);
    const ordine = grupat ? Object.keys(p.variante).sort() : amesteca(Object.keys(p.variante), r);
    const corecte = new Set(p.corecte);
    const alese = new Set();
    let incercari = 0;

    const verifica = el("button", { class: "buton", disabled: true }, "Verifică");
    const butoane = ordine.map((litera, i) => {
      const b = el("button", { class: "varianta" },
        el("span", { class: "litera" }, grupat ? litera : String.fromCharCode(65 + i)),
        el("span", {}, p.variante[litera]));
      b.addEventListener("click", () => {
        if (b.disabled) return;
        if (!multiplu) {
          alese.clear();
          butoane.forEach((x) => x.classList.remove("aleasa"));
        }
        if (alese.has(litera)) { alese.delete(litera); b.classList.remove("aleasa"); }
        else { alese.add(litera); b.classList.add("aleasa"); }
        verifica.disabled = alese.size === 0;
      });
      return b;
    });

    verifica.addEventListener("click", () => {
      const bine = alese.size === corecte.size && [...alese].every((l) => corecte.has(l));
      if (bine) return gata(incercari === 0 ? "prima" : "aDoua");
      incercari++;
      if (incercari >= 2) return gata("cuAjutor");
      // first miss: gently set aside the wrong picks, keep the right ones, try again
      ordine.forEach((l, i) => {
        if (alese.has(l) && !corecte.has(l)) {
          alese.delete(l);
          butoane[i].classList.remove("aleasa");
          butoane[i].classList.add("nu");
          scutura(butoane[i]);            // a little "no" shake, then it stays dimmed
        }
      });
      reactie("hmm");
      verifica.disabled = alese.size === 0;
      muffy(multiplu
        ? `Nu chiar. Mai gândește-te o dată: pot fi una sau mai multe variante corecte. Uite pagina ${p.pagina} din manual, dacă vrei.`
        : `Nu chiar. Mai gândește-te o dată, ai timp. Dacă vrei, e la pagina ${p.pagina} din manual.`);
    });

    const sec = el("section", {},
      el("h3", {}, T.intrebare),
      el("p", { class: "enunt" }, p.enunt),
      grupat && el("ol", { class: "afirmatii" },
        Object.keys(p.afirmatii).sort().map((n) => el("li", {}, el("span", { class: "nr" }, n), el("span", {}, p.afirmatii[n])))),
      el("p", { class: "cerinta" }, grupat
        ? "Complement grupat: judecă afirmațiile 1–4, apoi alege răspunsul."
        : multiplu ? "Alege toate variantele corecte." : "Alege o singură variantă."),
      el("div", { class: "variante" }, butoane),
      el("div", { class: "actiuni" }, verifica),
    );
    adauga(sec, deruleaza);

    // ----- step 4: result, explanation, reward -----
    function gata(rezultat) {
      butoane.forEach((b, i) => {
        b.disabled = true;
        if (corecte.has(ordine[i])) { b.classList.remove("nu"); b.classList.add("corecta"); }
      });
      // the Check button folds away instead of vanishing
      ascunde(verifica, [{ opacity: 1, transform: "none" }, { opacity: 0, transform: "scale(0.8)" }], 180).then(() => verifica.remove());

      const castig = inregistreaza(p, rezultat, item.control);
      const multumire = lab
        ? (rezultat === "cuAjutor" ? "Proba e lămurită. Data viitoare o rezolvi singură!" : "Proba e lămurită! ✨")
        : (item.control ? "„Mulțumesc! Mă simt mult mai bine.”" : "„Mulțumesc, doamna doctor!”");
      // the face and the words change with a quick flip, not a jump cut
      if (lab) poza.classList.add("lamurita");
      else schimba(poza, () => (poza.innerHTML = portret(nume, "vesel")));
      schimba(plangere, () => (plangere.textContent = multumire));
      muffy(rezultat === "prima" ? alege(BRAVO, Math.random) : rezultat === "aDoua" ? alege(BRAVO_A_DOUA, Math.random) : CU_AJUTOR);
      const prima = butoane.find((b, i) => corecte.has(ordine[i]));
      if (rezultat !== "cuAjutor") {
        reactie("hop");
        if (prima) confetti(prima.getBoundingClientRect(), rezultat === "prima" ? 26 : 14);
      }

      const urmatorul = coada(loc).coada[0];
      const final = el("section", {},
        el("h3", {}, "Muffy explică"),
        el("div", { class: "explicatie" },
          grupat && p.afirmatii_corecte && el("p", { style: "margin:0 0 .5rem;font-weight:800" },
            p.afirmatii_corecte.length
              ? `Afirmații adevărate: ${p.afirmatii_corecte.join(", ")}.`
              : "Toate cele patru afirmații sunt false."),
          el("p", { style: "margin:0 0 .5rem" }, p.explicatie_muffy),
          el("b", {}, `📖 ${cap.titlu}, pagina ${p.pagina} din manual`)),
        el("div", { class: "actiuni" },
          urmatorul && el("button", { class: "buton", onclick: () => urmatorulPacient(urmatorul) }, T.urmatorul),
          el("button", { class: urmatorul ? "buton secundar" : "buton", onclick: inchide }, T.inchide)),
      );
      // the tick, the confetti and the coins get a moment before the chart scrolls on
      adauga(final, true, 1100);

      // rewards fly from the right answer up to the counters; the number rolls up
      // when the last coin lands
      setTimeout(() => {
        const deLa = (prima || fisa).getBoundingClientRect();
        Promise.all([
          castig.banuti && zboaraCastig(`+${castig.banuti}`, deLa, "c-banuti"),
          castig.inimioare && zboaraCastig(`+${castig.inimioare}`, deLa, "c-inimioare", 250),
        ]).then(() => actualizeazaContoare(true));
      }, 300);
      if (castig.abtibild) setTimeout(() => toast("Muffy a lipit un abțibild nou în calendar! 🐾"), 1600);
      for (const pn of castig.pacheteNoi) {
        setTimeout(() => toast(`Ai terminat un pachet! Muffy a deblocat 10 cazuri noi la „${pn.titlu}”. 🎁`, 5000), castig.abtibild ? 5400 : 1600);
      }
    }
  }
}

// The patient walks out to the right and the chart slides away, then the next one comes in.
async function urmatorulPacient(item) {
  const r = $("#vizita");
  r.style.pointerEvents = "none";
  await Promise.all([
    anim(r.querySelector(".stanga"), [{ transform: "none", opacity: 1 }, { transform: "translateX(3rem)", opacity: 0 }], 260, USOR.iesire),
    anim(r.querySelector(".fisa"), [{ transform: "none", opacity: 1 }, { transform: "translateY(1.5rem)", opacity: 0 }], 260, USOR.iesire),
  ]);
  r.style.pointerEvents = "";
  deschideVizita(item, { urmator: true });
}

async function inchideVizita(loc) {
  const r = $("#vizita");
  // the clinic is already there underneath: start its welcome-back while the visit fades
  if (laIesire[loc]) laIesire[loc]();
  await ascunde(r, [{ opacity: 1, transform: "none" }, { opacity: 0, transform: "scale(1.03)" }], 260);
  r.replaceChildren();
}
