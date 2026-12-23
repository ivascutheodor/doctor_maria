// The gift box: it shakes, the lid flies off, and the note rises out of it.
//
// How a picture "opens": it is not one drawing but separate layers, stacked like paper.
// Back to front: the light, the note, the box, the lid. The note starts small and hidden
// behind the box, so moving it up looks like it comes out from inside. The browser only moves flat layers; the order makes the depth.
//
// The steps run one after another with "await": each line waits for the movement
// before it to finish, so the code reads like the scene plays.

import { el, asteapta } from "./ui.js";
import { anim, ascunde, confetti, USOR } from "./miscare.js";

const strat = (clasa, desen) => el("div", { class: `cutie-strat ${clasa}`, html: `<svg viewBox="0 0 200 200" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true">${desen}</svg>` });

const INTERIOR = `<path d="M30 88h140v24H30z" fill="#8f3248"/>`;
const FATA = `<path d="M30 96h140v84a8 8 0 0 1-8 8H38a8 8 0 0 1-8-8z" fill="#ee6f86" stroke="#b84d66" stroke-width="4"/>
  <g fill="#fff" opacity=".35"><circle cx="52" cy="122" r="5"/><circle cx="66" cy="160" r="5"/><circle cx="148" cy="122" r="5"/><circle cx="134" cy="160" r="5"/></g>
  <path d="M86 96h28v92H86z" fill="#f6c859" stroke="#c99a35" stroke-width="3"/>`;
const CAPAC = `<path d="M22 66h156a6 6 0 0 1 6 6v20a6 6 0 0 1-6 6H22a6 6 0 0 1-6-6V72a6 6 0 0 1 6-6z" fill="#f58b9e" stroke="#b84d66" stroke-width="4"/>
  <path d="M84 66h32v32H84z" fill="#f6c859" stroke="#c99a35" stroke-width="3"/>
  <g fill="#f6c859" stroke="#c99a35" stroke-width="4"><path d="M100 64C84 20 32 18 40 44c5 17 38 20 60 20z"/><path d="M100 64c16-44 68-46 60-20-5 17-38 20-60 20z"/><path d="M90 52h20a5 5 0 0 1 5 5v9a5 5 0 0 1-5 5H90a5 5 0 0 1-5-5v-9a5 5 0 0 1 5-5z"/></g>`;

// Plays the whole scene. Resolves when Maria closes the note.
export async function deschideCadoul({ abtibild, bilet, buton }) {
  const lumina = el("div", { class: "cadou-lumina" });
  const capac = strat("capac", CAPAC);
  const cutie = el("div", { class: "cadou-cutie" }, strat("interior", INTERIOR), strat("fata", FATA), capac);
  const randuri = bilet.map((r) => el("p", {}, r));
  const gata = el("button", { class: "buton" }, buton);
  const hartie = el("div", { class: "cadou-bilet" }, el("div", { class: "cadou-abtibild", html: abtibild }), randuri, gata);
  const ecran = el("div", { class: "cadou-ecran", role: "dialog", "aria-label": "Cadoul de Crăciun" }, lumina, hartie, cutie);
  // hidden until their turn comes (opacity, so the note already has its final size)
  for (const e of [lumina, hartie, ...randuri, gata]) e.style.opacity = 0;
  gata.disabled = true;
  document.getElementById("joc").append(ecran);

  anim(ecran, [{ opacity: 0 }, { opacity: 1 }], 300);
  await anim(cutie, [{ transform: "translateY(-6rem) scale(0.4)", opacity: 0 }, { transform: "none", opacity: 1 }], 550, USOR.arc);
  await asteapta(250);

  // something moves inside: three shakes, each stronger
  const rot = (g, y = 0) => ({ transform: `translateY(${y}rem) rotate(${g}deg)` });
  await anim(cutie, [rot(0), rot(-3), rot(3), rot(0), rot(0), rot(-5, -0.3), rot(5, -0.3), rot(0), rot(0), rot(-8, -0.7), rot(8, -0.7), rot(-6, -0.4), rot(0)], 1500, "ease-in-out");
  // it squashes down before the jump ("anticipation"): the eye expects the pop
  await anim(cutie, [{ transform: "none" }, { transform: "scale(1.08, 0.88)" }], 180, "ease-out");

  // pop: the lid flies up and away, light and confetti come out
  anim(cutie, [{ transform: "scale(1.08, 0.88)" }, { transform: "scale(0.96, 1.06)", offset: 0.4 }, { transform: "none" }], 450, "ease-out");
  anim(capac, [
    { transform: "none", opacity: 1 },
    { transform: "translate(5rem, -15rem) rotate(50deg)", opacity: 1, offset: 0.55 },
    { transform: "translate(11rem, -9rem) rotate(130deg)", opacity: 0 },
  ], 950, "cubic-bezier(.2, .7, .5, 1)");
  anim(lumina, [{ transform: "scale(0.2)", opacity: 0 }, { transform: "scale(1)", opacity: 1 }], 800);
  confetti(cutie.getBoundingClientRect(), 40);
  await asteapta(350);

  // the note rises from inside while the box makes room for it
  anim(cutie, [{ transform: "none" }, { transform: "translateY(14rem) scale(0.7)" }], 1000, "cubic-bezier(.4, 0, .2, 1)");
  await anim(hartie, [
    { transform: "translateY(9rem) scale(0.25)", opacity: 0 },
    { transform: "translateY(4rem) scale(0.5)", opacity: 1, offset: 0.35 },
    { transform: "none", opacity: 1 },
  ], 1000, "cubic-bezier(.3, .9, .3, 1)");

  // then the words, one line at a time
  for (const r of randuri) {
    await anim(r, [{ transform: "translateY(0.8rem)", opacity: 0 }, { transform: "none", opacity: 1 }], 700);
    await asteapta(250);
  }
  gata.disabled = false;
  anim(gata, [{ opacity: 0 }, { opacity: 1 }], 400);
  await new Promise((inchide) => gata.addEventListener("click", inchide, { once: true }));
  await ascunde(ecran, [{ opacity: 1 }, { opacity: 0 }], 300);
  ecran.remove();
}
