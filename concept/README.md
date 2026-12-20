# Concept art (v1)

| File | What it is |
|---|---|
| `clinic_room.svg` / `.png` | The clinic as a 2.5D isometric "miniature room", cozy Christmas, modern clinic |
| `muffy.svg` / `.png` | Muffy character concept + colour palette, based on Maria's photos |
| `maria.svg` / `.png` | Dr. Maria character concept in a white doctor's coat, same style as Muffy |
| `theo.svg` / `.png` | Theo in 3 hairstyles (buzz cut, medium, long curly), same style |
| `tools/theo.py` | Generates `theo.svg`: one character function, only the hair changes |
| `tools/room.py` | Generates `clinic_room.svg` from 3D coordinates (isometric projection) |
| `tools/render.js` | Turns an SVG into a PNG with Playwright: `node render.js in.svg out.png 2` |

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
