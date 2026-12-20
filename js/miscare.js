// Mișcare — small helpers that make every change on screen move smoothly.
//
// Two ideas run through this file:
//
// 1. Animate only "transform" and "opacity". The browser can hand those two to the
//    graphics chip (the GPU): it moves or fades a picture it already drew, without
//    drawing it again. Changing width, height, top, left or shadows makes the browser
//    redo the layout and repaint every frame, and that is what makes animations stutter.
//
// 2. Never let something vanish in one frame. Showing a thing is easy (CSS plays an
//    entrance animation when it appears), but `hidden = true` removes it instantly.
//    So to hide, we first play an exit animation with the Web Animations API
//    (element.animate), wait for it to finish, and only then hide the element.

// Someone who turned on "Reduce Motion" on the iPad gets quick fades, no movement.
const mediaCalm = matchMedia("(prefers-reduced-motion: reduce)");
export const calm = () => mediaCalm.matches;

// "Easing" curves: how speed changes during a movement. Things in real life don't
// start or stop instantly; they speed up and slow down. These are the game's three.
export const USOR = {
  iesire: "cubic-bezier(.4, 0, 1, 1)",        // speeds up as it leaves
  intrare: "cubic-bezier(.2, .8, .3, 1)",     // arrives fast, settles gently
  arc: "cubic-bezier(.3, 1.4, .5, 1)",        // overshoots a little, like a spring
};

// Plays an animation and resolves when it ends. Calm mode: only the opacity part, short.
export function anim(elem, cadre, ms = 250, easing = USOR.intrare) {
  if (!elem || !elem.animate) return Promise.resolve();
  if (calm()) {
    cadre = cadre.map((c) => ("opacity" in c ? { opacity: c.opacity } : {}));
    ms = Math.min(ms, 160);
  }
  return elem.animate(cadre, { duration: ms, easing, fill: "both" }).finished.catch(() => {});
}

// Hides an element after an exit animation (by default: fade out and sink a little).
// The animation is removed afterwards, so the next time the element is shown its own
// CSS entrance animation plays normally.
const iesiri = new WeakMap();
export async function ascunde(elem, cadre = [{ opacity: 1 }, { opacity: 0, transform: "scale(0.96)" }], ms = 200) {
  if (!elem || elem.hidden) return;
  if (iesiri.has(elem)) return iesiri.get(elem).gata;   // already leaving
  const iesire = { anulata: false };
  iesire.gata = (async () => {
    elem.style.pointerEvents = "none";                   // no taps on something that is leaving
    const a = elem.animate ? elem.animate(cadre.map((c) => (calm() ? { opacity: c.opacity } : c)),
      { duration: calm() ? 150 : ms, easing: USOR.iesire, fill: "forwards" }) : null;
    iesire.a = a;
    await a?.finished.catch(() => {});
    iesiri.delete(elem);
    if (iesire.anulata) return;                          // shown again while it was leaving: stay
    elem.hidden = true;
    elem.style.pointerEvents = "";
    a?.cancel();
  })();
  iesiri.set(elem, iesire);
  return iesire.gata;
}

// Something that is fading out is needed again (e.g. a panel closes and a new one opens
// right away): stop the exit, so it doesn't hide the new content when it ends.
// Returns true if it was leaving.
export function anuleazaIesirea(elem) {
  const iesire = iesiri.get(elem);
  if (!iesire) return false;
  iesire.anulata = true;
  iesire.a?.cancel();
  elem.style.pointerEvents = "";
  return true;
}

// A number that counts up (or down) to its new value instead of jumping.
// requestAnimationFrame runs our function once per screen refresh (60 times a second),
// so each step lands exactly on a frame. Changing a few digits of text is cheap.
const numaratori = new WeakMap();
export function numara(span, tinta, ms = 700) {
  const start = Number(span.textContent) || 0;
  cancelAnimationFrame(numaratori.get(span));
  if (calm() || start === tinta) { span.textContent = tinta; return; }
  const t0 = performance.now();
  const pas = (t) => {
    const k = Math.min(1, (t - t0) / ms);
    const lin = 1 - Math.pow(1 - k, 3);                  // "ease-out cubic": fast, then slower
    span.textContent = Math.round(start + (tinta - start) * lin);
    if (k < 1) numaratori.set(span, requestAnimationFrame(pas));
  };
  numaratori.set(span, requestAnimationFrame(pas));
}

// Swaps an element's picture or text with a quick "flip": shrink and fade out,
// change the content, then pop back in. Used when a patient's face changes.
export async function schimba(elem, schimbare) {
  await anim(elem, [{ opacity: 1, transform: "scale(1)" }, { opacity: 0, transform: "scale(0.9)" }], 140, USOR.iesire);
  schimbare();
  await anim(elem, [{ opacity: 0, transform: "scale(0.9)" }, { opacity: 1, transform: "scale(1)" }], 320, USOR.arc);
}

// A short shake, for a wrong answer: "not this one".
export const scutura = (elem) => anim(elem, [
  { transform: "translateX(0)" }, { transform: "translateX(-0.5rem)" }, { transform: "translateX(0.45rem)" },
  { transform: "translateX(-0.3rem)" }, { transform: "translateX(0.15rem)" }, { transform: "translateX(0)" },
], 420, "ease-out");

// A little burst of confetti from a point, for a right answer. Each piece is a tiny
// div that only moves (transform) and fades (opacity), then removes itself.
const CULORI = ["#f6c859", "#ee9fac", "#8fd0c0", "#a9a3ee", "#9cc2ff"];
export function confetti(deLa, n = 16) {
  if (calm()) return;
  const joc = document.getElementById("joc");
  const x = deLa.left + deLa.width / 2, y = deLa.top + deLa.height / 2;
  for (let i = 0; i < n; i++) {
    const c = document.createElement("i");
    c.className = "confetti";
    c.style.left = `${x}px`;
    c.style.top = `${y}px`;
    c.style.background = CULORI[i % CULORI.length];
    joc.append(c);
    const unghi = (Math.PI * 2 * i) / n + Math.random() * 0.4;
    const d = 60 + Math.random() * 70;
    const dx = Math.cos(unghi) * d, dy = Math.sin(unghi) * d - 30;
    c.animate([
      { transform: "translate(-50%, -50%) scale(0.4) rotate(0deg)", opacity: 1 },
      { transform: `translate(calc(-50% + ${dx}px), calc(-50% + ${dy}px)) scale(1) rotate(${200 + Math.random() * 300}deg)`, opacity: 1, offset: 0.6 },
      { transform: `translate(calc(-50% + ${dx * 1.1}px), calc(-50% + ${dy + 50}px)) scale(0.8) rotate(520deg)`, opacity: 0 },
    ], { duration: 900 + Math.random() * 300, easing: "cubic-bezier(.2, .7, .4, 1)" }).finished.then(() => c.remove(), () => c.remove());
  }
}

// iPad Safari quirk: the ":active" style (our "pressed" look) only shows on a touch
// if the page listens for touchstart somewhere. An empty listener is enough.
// "passive" tells Safari we never block scrolling, so scrolling stays smooth.
document.addEventListener("touchstart", () => {}, { passive: true });

// How a speech bubble leaves: shrinks back toward where it came from.
export const IESIRE_BULA = [{ opacity: 1, transform: "scale(1)" }, { opacity: 0, transform: "scale(0.85)" }];
