# Concept art (v1)

| File | What it is |
|---|---|
| `clinic_room.svg` / `.png` | The clinic as a 2.5D isometric "miniature room", cozy Christmas, modern clinic |
| `muffy.svg` / `.png` | Muffy character concept + colour palette, based on Maria's photos |
| `maria.svg` / `.png` | Dr. Maria character concept in a white doctor's coat, same style as Muffy |
| `theo.svg` / `.png` | Theo in 3 hairstyles (buzz cut, medium, long curly), same style |
| `tools/theo.py` | Generates `theo.svg`: one character function, only the hair changes |
| `tools/room.py` | Generates `clinic_room.svg` from 3D coordinates (isometric projection) |
| `gradina.svg` / `.png` | Grădina: winter greenhouse against the clinic wall, 3x3 pots, garden full (9/9) |
| `gradina_floare.svg` / `.png` | Close-up after tapping a pot: the flower big, growth (day 7 of 10), watering timer, "Scoate floarea" |
| `gradina_catalog.svg` / `.png` | The 25 flowers to choose from + the "Grădina e plină" swap dialog |
| `magazin.svg` / `.png` | Magazinul: Christmas-market stall in front of the clinic, Muffy as shopkeeper |
| `magazin_rafturi.svg` / `.png` | Front view of the stall after tapping it: 3 shelves + the hearts-only glass case, with prices |
| `tools/flowers.py` | The 25 flowers + Christmas tree as "recipes", each in 4 growth stages (soil, sprout, bud, bloom) |
| `tools/garden_shop.py` | Generates the 5 garden/shop SVGs above (reuses Muffy's game sprite from `assets/muffy.svg`) |
| `tools/render.js` | Turns an SVG into a PNG with Playwright: `node render.js in.svg out.png 2` (embeds the Nunito font) |

## Isometric projection in one formula

Every object in the room has 3D coordinates `(x, y, z)`. The screen position is:

```
screenX = originX + (x - y) * U
screenY = originY + (x + y) * U/2 - z * ZU
```

There is no perspective: things far away are the same size as things close by.
That's why games like Hay Day use it: every tile, chair and tree can be drawn once
and reused anywhere on the grid. Objects are drawn back to front (smaller `x + y`
first), so nearer things cover farther ones ("painter's algorithm").

## Design notes

- **Theo's hairstyle (decided by Theo, 2026-12-20):** all three versions are used.
  Theo appears with **long curly hair about 75% of the time**. The other ~25% are
  "easter eggs": he shows up with the **medium** or the **buzz cut** hair instead.
- **Muffy is a girl:** use feminine Romanian forms (e.g. „asistenta clinicii”).

## Grădina and Magazinul (concept, 2026-12-20)

- **Grid:** 3x3 pots (Theo: a small garden). Flowers are decoration only, they never give hints.
- **Tap a pot → close-up:** the camera zooms onto that pot; the rest of the greenhouse goes out of focus.
  The close-up shows growth (10% a day, beautiful at day 10), the watering timer and two buttons:
  *Udă* (only when it's due) and *Scoate floarea*.
- **Watering marks in the garden:** a pulsing drop over a thirsty pot; a blue ring that empties
  until the next watering is due (e.g. every 6 h) over a freshly watered one.
- **25 flowers:** Lalea, Trandafir, Orhidee, Crin, Bujor, Lotus, Floarea-soarelui, Lavandă, Hortensie,
  Magnolie, Floare de cireș, Camelie, Dalie, Gardenie, Iasomie, Zambilă, Narcisă, Iris, Gerbera,
  Anemonă, Liliac, Mac, Crăciuniță, Lăcrămioare, Ghiocel. Plus the little Christmas tree (Brăduț).
  Rare ones (Lotus, Magnolie, Floare de cireș) cost inimioare; the rest bănuți. Prices in the art are placeholders.
- **Garden full:** picking a new flower when all 9 pots are used opens "Grădina e plină!": Maria taps
  the flower that leaves. Proposal: it isn't lost, it's pressed into an *Ierbar* (album) and can be
  replanted for free later.
- **Shop:** the isometric stall is the overview; tapping it zooms to a front view where prices are
  readable. Shelves: Flori, Camera, Muffy; hearts-only items in the glass case on top. Items she can't
  afford yet are pale but visible, so she knows what to save for.
