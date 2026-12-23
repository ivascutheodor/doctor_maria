# Clinica

A cozy Christmas web game for Maria: she runs a small clinic with her cat Muffy as
her assistant, and every patient is a case from her UMF exam syllabus (biology and
organic chemistry). Made to be played in Safari on an iPad Pro, added to the Home
Screen, and to work offline.

## What works now (v0.1, skeleton)

- **The clinic** opens at night with the lights off and Muffy asleep. A tap wakes
  her: the lights come on, she hops onto the rug and says „Bună dimineața, Dr. Maria!”.
- **Round buttons** on the edges: *Sala de așteptare*, *Jurnal*, *Laborator*, *Grădina*,
  *Magazin* and *Calendar*.
- **Calendar**: a sticker for every day with at least one solved case; tap a day to see what
  she did then. It starts on 25 Dec 2026 (`INCEPUT` in `js/zile.js`),
  never resets and says nothing about empty days. Special days (golden
  sticker, wrapped until the day comes) are in `ZILE_SPECIALE` in `js/calendar.js`; Theo's
  note goes in `bilet`. The data is in `js/zile.js`.
- **Grădina**: a winter greenhouse with a 3x3 grid of pots (the first visit gives a brăduț).
  Tap a pot to zoom onto it: water it (lasts 6 h, then it is thirsty again; it never dies),
  each day with a watering = +10%, fully grown on day 10 (soil, sprout, bud, flower).
  *Flori* = the catalogue of 25 flowers; when all 9 pots are full you pick one to swap out.
  A removed flower goes to the *Ierbar* with its days and can be replanted for free.
  Flowers are decoration only, never hints.
- **Magazin**: a market stall; tap it for the shelves (Muffy, Camera, Flori, and a glass case
  bought with inimioare). 54 things in all (25 flowers aside): 23 for Muffy, 21 for the clinic,
  10 rare ones in the glass case. Each shelf place keeps its thing until it is bought; the next
  time Maria walks in, the next thing in line takes that place, so the shelves never empty.
  Every thing has a *slot* (one rug, one hat, one picture on the wall...): the new one goes out,
  the old one goes to **Dulapul meu**, where anything can be put on / taken off for free.
  The letter from Theo is a placeholder text in `js/magazin.js` (`SCRISOARE`).
- **Laborator**: the chemistry room. It slides in from the clinic; Maria and Muffy wear
  safety goggles, and today's **samples** stand on the bench as flasks to tap. The clinic gets
  only biology patients, the lab only chemistry samples, and there is **no daily limit**:
  three wait in each room and a new one comes in every time one is solved. Both share bănuți, inimioare, packs of 10 and the first-try counters.
  *Caietul de laborator* shows the chemistry books, with "Adu o probă de aici".
- **Patient visits** with the real cases from `probleme/*.json`: complaint, examination
  tools or a document, the question with shuffled options, a gentle retry, Muffy's
  explanation and the textbook page.
- **No daily limit**: 3 patients wait at a time and the next one walks in as soon as one is done, picked so no pattern shows (see `js/cazuri.js`), plus at most one
  *control* waiting at a time (a case missed earlier coming back). Patients not seen keep waiting.
- **Jurnal**: one book per chapter with the counter *corecte din prima / deblocate*
  (e.g. `7/20`) and the progress of the current pack of 10. A finished pack unlocks the next.
- **Bănuți** (10 first try, 5 on the retry, nothing once Muffy has shown the answer) and **inimioare**
  (from controls). No answer ever takes anything away.
- **Saved progress** in the iPad's storage; **offline** after the first visit.

## Run it on the PC

The game needs a small web server (browsers do not load the case files from a plain
double-clicked file). In the repo folder:

```
python -m http.server 8000
```

Then open http://localhost:8000 in Chrome or Edge. To start over, open the browser's
console and run `localStorage.clear()`, then reload.

**On the iPad, same Wi-Fi:** open `http://<PC's IP address>:8000` in Safari (find the IP
with `ipconfig`). Everything plays, but offline mode needs HTTPS, so it only switches on
once the game is hosted (for example on GitHub Pages).

## Files

| Path | What it is |
|---|---|
| `index.html` | The page: the clinic layers, counters, buttons, panels |
| `css/joc.css` | All the looks and animations |
| `js/main.js` | Starting the game, the clinic, the waiting room and the journal |
| `js/laborator.js` | The lab scene: samples on the bench, "Probe de azi", going back to the clinic |
| `css/laborator.css` | The lab's looks: slide-in, flame and bubbles, samples, lab-style visit |
| `js/vizita.js` | One patient visit, step by step |
| `js/cazuri.js` | Loads the case bank, packs of 10, counters, choosing patients, rewards |
| `js/pacienti.js` | Patient portraits drawn with code |
| `js/stare.js` | Saving and loading progress |
| `js/aleator.js` | Seeded randomness (same patients after a reload) |
| `js/ui.js` | Small helpers and the icons |
| `js/gradina.js` | The garden: pots, watering and growth, close-up, catalogue, swapping, Ierbar |
| `js/magazin.js` | The shop: stall, shelves, price tags, buying, the letter |
| `js/decor.js` | Puts bought things in the clinic and dresses Muffy |
| `css/gradina.css` | Looks for the garden, close-up, catalogue and shop |
| `tools/decor_noi.py` | Recipes for the 40 newer shop things: name, price, slot, drawing (shelf picture, and for Muffy what she wears) |
| `tools/gradina_assets.py` | Rebuilds the garden/shop backdrops and `assets/gradina.json` (pots, 25 flowers by stage, shop items) from `concept/tools/garden_shop.py` |
| `js/miscare.js` | Motion helpers: animated hiding, count-up numbers, flips, shake, confetti, Reduce Motion |
| `sw.js` | Service worker: keeps the game working offline |
| `manifest.webmanifest` | Name, icon and full-screen mode for "Add to Home Screen" |
| `assets/` | Sprites made from `concept/`, icons, the Nunito font (SIL Open Font License) |
| `tools/make_assets.py` | Rebuilds `assets/*.svg` from the concept art |
| `tools/lab_room.py` | Draws `assets/laborator.svg`, `assets/muffy_lab.svg` and `assets/maria_lab.svg` (both with goggles) |
| `tools/icons.js` | Rebuilds the Home Screen icons (`node tools/icons.js`) |
| `probleme/` | The case bank (see its README) |
| `concept/` | Concept art and its generators |

The game reads `probleme/*.json` when it starts, so fixing or adding cases needs no
change in the code.
