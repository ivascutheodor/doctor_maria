"""Generates assets/laborator.svg: Muffy's chemistry lab, the clinic's sister room.

Run from the repo root:  python tools/lab_room.py

It uses the same isometric camera as the clinic (concept/tools/room.py):
    sx = OX + (x - y) * U
    sy = OY + (x + y) * U / 2 - z * ZU
so both rooms have the same size and shape, and the game can swap one for the
other in the same frame (1200 x 945 after cropping, like assets/camera.svg).

Objects are drawn back to front ("painter's algorithm"): whatever is drawn last
covers what is behind it, so we start in the back corner and walk toward the camera.
Some shapes get a class (bec, flacara, bula-lab, fum) so the CSS can animate them.
"""
import math, random, pathlib

U, ZU = 48, 54
OX, OY = 600, 560
W, H = 1200, 1120
ROOM, WALL_H = 10, 7

out = []

def P(x, y, z=0):
    return (OX + (x - y) * U, OY + (x + y) * U / 2 - z * ZU)

def pts(*p3):
    return " ".join(f"{a:.1f},{b:.1f}" for a, b in (P(*p) for p in p3))

def shade(hexc, f):
    r, g, b = (int(hexc[i:i + 2], 16) for i in (1, 3, 5))
    if f <= 1:
        r, g, b = (int(c * f) for c in (r, g, b))
    else:
        t = f - 1
        r, g, b = (int(c + (255 - c) * t) for c in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"

def poly(points, fill, extra=""):
    out.append(f'<polygon points="{points}" fill="{fill}" {extra}/>')

OUTLINE = 'stroke="#3d3550" stroke-opacity="0.25" stroke-width="1.2" stroke-linejoin="round"'

def box(x, y, z, dx, dy, dz, c, outline=True, top=None):
    o = OUTLINE if outline else ""
    poly(pts((x, y + dy, z), (x + dx, y + dy, z), (x + dx, y + dy, z + dz), (x, y + dy, z + dz)), shade(c, 0.86), o)
    poly(pts((x + dx, y, z), (x + dx, y + dy, z), (x + dx, y + dy, z + dz), (x + dx, y, z + dz)), shade(c, 0.74), o)
    poly(pts((x, y, z + dz), (x + dx, y, z + dz), (x + dx, y + dy, z + dz), (x, y + dy, z + dz)), top or c, o)

def floor_ellipse(cx, cy, z, r, fill, extra=""):
    sx, sy = P(cx, cy, z)
    out.append(f'<ellipse cx="{sx:.1f}" cy="{sy:.1f}" rx="{r * U:.1f}" ry="{r * U * 0.5:.1f}" fill="{fill}" {extra}/>')

def cylinder(cx, cy, z, r, h, c, top=None):
    x0, y0 = P(cx, cy, z)
    x1, y1 = P(cx, cy, z + h)
    rx, ry = r * U, r * U * 0.5
    gid = f"cyl{len(out)}"
    out.append(f'<defs><linearGradient id="{gid}" x1="0" x2="1"><stop offset="0" stop-color="{shade(c, 0.95)}"/>'
               f'<stop offset="0.55" stop-color="{shade(c, 0.82)}"/><stop offset="1" stop-color="{shade(c, 0.66)}"/></linearGradient></defs>')
    out.append(f'<path d="M{x0 - rx:.1f},{y0:.1f} A{rx:.1f},{ry:.1f} 0 0 0 {x0 + rx:.1f},{y0:.1f} L{x1 + rx:.1f},{y1:.1f} '
               f'A{rx:.1f},{ry:.1f} 0 0 1 {x1 - rx:.1f},{y1:.1f} Z" fill="url(#{gid})" {OUTLINE}/>')
    out.append(f'<ellipse cx="{x1:.1f}" cy="{y1:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{top or c}" {OUTLINE}/>')

def lwall_rect(y0, y1, z0, z1, fill, x=0.02, extra=""):
    poly(pts((x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)), fill, extra)

def rwall_rect(x0, x1, z0, z1, fill, y=0.02, extra=""):
    poly(pts((x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)), fill, extra)

# A flat drawing glued to the right wall: local x follows the wall, local y goes down.
def on_rwall(x, z, inner, y=0.02):
    sx, sy = P(x, y, z)
    out.append(f'<g transform="matrix(1 0.5 0 1 {sx:.1f} {sy:.1f})">{inner}</g>')

def erlenmeyer(x, y, z, s, liquid, level=0.55, cls=""):
    """A conical flask, drawn flat in screen space (it is round, so it looks the same from any side)."""
    bx, by = P(x, y, z)
    h, wb, wn = 46 * s, 22 * s, 6 * s
    neck = by - h
    body = f"M{bx - wn:.1f},{neck:.1f} L{bx - wn:.1f},{by - h * 0.62:.1f} L{bx - wb:.1f},{by - 3 * s:.1f} Q{bx - wb:.1f},{by:.1f} {bx - wb + 4 * s:.1f},{by:.1f} " \
           f"L{bx + wb - 4 * s:.1f},{by:.1f} Q{bx + wb:.1f},{by:.1f} {bx + wb:.1f},{by - 3 * s:.1f} L{bx + wn:.1f},{by - h * 0.62:.1f} L{bx + wn:.1f},{neck:.1f} Z"
    lh = h * 0.62 * level
    t = lh / (h * 0.62)
    lw = wb - (wb - wn) * t
    liq = f"M{bx - lw:.1f},{by - lh:.1f} L{bx + lw:.1f},{by - lh:.1f} L{bx + wb:.1f},{by - 3 * s:.1f} Q{bx + wb:.1f},{by:.1f} {bx + wb - 4 * s:.1f},{by:.1f} " \
          f"L{bx - wb + 4 * s:.1f},{by:.1f} Q{bx - wb:.1f},{by:.1f} {bx - wb:.1f},{by - 3 * s:.1f} Z"
    out.append(f'<ellipse cx="{bx:.1f}" cy="{by:.1f}" rx="{wb:.1f}" ry="{wb * 0.4:.1f}" fill="#000" opacity="0.1"/>')
    out.append(f'<g class="{cls}"><path d="{liq}" fill="{liquid}" opacity="0.9"/>'
               f'<path d="{body}" fill="#e9f6fb" fill-opacity="0.35" stroke="#7d93a6" stroke-width="{1.6 * s:.1f}" stroke-linejoin="round"/>'
               f'<rect x="{bx - wn - 1.5 * s:.1f}" y="{neck - 2 * s:.1f}" width="{2 * wn + 3 * s:.1f}" height="{3 * s:.1f}" rx="1" fill="#7d93a6"/>'
               f'<path d="M{bx - wb * 0.55:.1f},{by - 6 * s:.1f} L{bx - wn * 0.6:.1f},{by - h * 0.55:.1f}" stroke="#fff" stroke-width="{2 * s:.1f}" opacity="0.6" stroke-linecap="round"/></g>')
    return bx, neck

def bottle(x, y, z, c, s=1.0, label="#fffaf0"):
    """A brown/coloured reagent bottle with a label (screen space)."""
    bx, by = P(x, y, z)
    w, h = 11 * s, 30 * s
    out.append(f'<rect x="{bx - w:.1f}" y="{by - h:.1f}" width="{2 * w:.1f}" height="{h:.1f}" rx="{4 * s:.1f}" fill="{c}" stroke="#3d355033" stroke-width="1.2"/>'
               f'<rect x="{bx - w * 0.45:.1f}" y="{by - h - 7 * s:.1f}" width="{w * 0.9:.1f}" height="{8 * s:.1f}" rx="1.5" fill="{shade(c, 0.7)}"/>'
               f'<rect x="{bx - w * 0.75:.1f}" y="{by - h * 0.68:.1f}" width="{w * 1.5:.1f}" height="{h * 0.36:.1f}" rx="2" fill="{label}"/>'
               f'<rect x="{bx - w * 0.5:.1f}" y="{by - h * 0.58:.1f}" width="{w:.1f}" height="2" fill="#b9a9b9"/>'
               f'<rect x="{bx - w * 0.85:.1f}" y="{by - h * 0.95:.1f}" width="{3 * s:.1f}" height="{h * 0.8:.1f}" rx="1.5" fill="#fff" opacity="0.35"/>')

random.seed(11)

# ---------- palette ----------
LAV = "#c6c0e6"        # left wall: soft lavender (the chemistry colour of the journal)
MINTW = "#bfe3d8"      # right wall: pale mint
TILE_A, TILE_B = "#eef1ec", "#e1e8e4"
WHITE = "#f7f5f0"
MINT = "#8fd0c0"
PINK = "#f2b8c3"
RED = "#d9535f"
GOLD = "#f6c859"
TREE = "#3f8a5c"
SLATE = "#46556b"      # bench worktop

out.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 140 1200 945" font-family="Nunito, \'Trebuchet MS\', \'DejaVu Sans\', sans-serif">')
out.append("""<defs>
  <linearGradient id="night" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#1f2b5c"/><stop offset="1" stop-color="#5a6aa8"/>
  </linearGradient>
  <radialGradient id="glow" cx="50%" cy="50%" r="50%">
    <stop offset="0" stop-color="#ffe9a8" stop-opacity="0.55"/><stop offset="1" stop-color="#ffe9a8" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="hoodglow" cx="50%" cy="40%" r="70%">
    <stop offset="0" stop-color="#e9fff8"/><stop offset="1" stop-color="#bfe8dc"/>
  </radialGradient>
  <linearGradient id="flame" x1="0" y1="1" x2="0" y2="0">
    <stop offset="0" stop-color="#3f7bff"/><stop offset="0.6" stop-color="#8fc0ff"/><stop offset="1" stop-color="#d9ecff" stop-opacity="0.2"/>
  </linearGradient>
  <filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="6"/></filter>
  <filter id="blur2"><feGaussianBlur stdDeviation="2"/></filter>
</defs>""")

# soft shadow under the diorama
fx, fy = P(ROOM / 2, ROOM / 2, -0.6)
out.append(f'<ellipse cx="{fx:.0f}" cy="{fy + 30:.0f}" rx="560" ry="150" fill="#0d1230" opacity="0.45" filter="url(#soft)"/>')

# ---------- floor: slab + big pale tiles (labs have tiles, not wood) ----------
T = 0.55
poly(pts((0, ROOM, -T), (ROOM, ROOM, -T), (ROOM, ROOM, 0), (0, ROOM, 0)), "#b9c4c0")
poly(pts((ROOM, 0, -T), (ROOM, ROOM, -T), (ROOM, ROOM, 0), (ROOM, 0, 0)), "#97a39f")
for i in range(ROOM):
    for j in range(ROOM):
        poly(pts((i, j, 0), (i + 1, j, 0), (i + 1, j + 1, 0), (i, j + 1, 0)), TILE_A if (i + j) % 2 else TILE_B,
             'stroke="#cfd8d3" stroke-width="1"')

# ---------- walls (lower part: white ceramic tiles, a lab classic) ----------
WT = 0.45
box(-WT, -WT, -T, WT, ROOM + WT, WALL_H + T, "#efe9df", outline=False, top="#fbf8f2")
box(0, -WT, -T, ROOM, WT, WALL_H + T, "#efe9df", outline=False, top="#fbf8f2")
poly(pts((0, 0, 0), (0, ROOM, 0), (0, ROOM, WALL_H), (0, 0, WALL_H)), LAV)
poly(pts((0, 0, 0), (ROOM, 0, 0), (ROOM, 0, WALL_H), (0, 0, WALL_H)), MINTW)
lwall_rect(0, ROOM, 0, 2, "#f4f3f6")
rwall_rect(0, ROOM, 0, 2, "#f3f6f4")
for k in range(1, 4):
    z = k * 0.5
    out.append(f'<polyline points="{pts((0.02, 0, z), (0.02, ROOM, z))}" stroke="#d9d6e3" stroke-width="1.2" fill="none"/>')
    out.append(f'<polyline points="{pts((0, 0.02, z), (ROOM, 0.02, z))}" stroke="#d6e0db" stroke-width="1.2" fill="none"/>')
for k in range(1, ROOM * 2):
    t = k * 0.5
    out.append(f'<polyline points="{pts((0.02, t, 0), (0.02, t, 2))}" stroke="#d9d6e3" stroke-width="1.2" fill="none"/>')
    out.append(f'<polyline points="{pts((t, 0.02, 0), (t, 0.02, 2))}" stroke="#d6e0db" stroke-width="1.2" fill="none"/>')
out.append(f'<polyline points="{pts((0.01, 0, 2), (0.01, ROOM, 2))}" stroke="{WHITE}" stroke-width="5" fill="none"/>')
out.append(f'<polyline points="{pts((0, 0.01, 2), (ROOM, 0.01, 2))}" stroke="{WHITE}" stroke-width="5" fill="none"/>')
out.append(f'<polyline points="{pts((0, 0, 0), (0, 0, WALL_H))}" stroke="#000" stroke-opacity="0.12" stroke-width="6"/>')

# ---------- left wall: the same snowy window as the clinic ----------
wy0, wy1, wz0, wz1 = 3.6, 7.6, 2.7, 6.1
lwall_rect(wy0 - 0.2, wy1 + 0.2, wz0 - 0.2, wz1 + 0.2, WHITE)
lwall_rect(wy0, wy1, wz0, wz1, "url(#night)")
mx, my = P(0.02, 6.6, 5.4)
out.append(f'<circle cx="{mx:.0f}" cy="{my:.0f}" r="15" fill="#fff6d8"/>')
poly(pts((0.02, wy0, wz0), (0.02, wy0, 3.4), (0.02, 4.6, 3.9), (0.02, 5.8, 3.3), (0.02, 6.8, 3.8), (0.02, wy1, 3.5), (0.02, wy1, wz0)), "#eef3ff")
for ty, tz in ((4.3, 3.75), (5.0, 3.55), (6.6, 3.6)):
    poly(pts((0.02, ty - 0.3, tz), (0.02, ty + 0.3, tz), (0.02, ty, tz + 0.9)), "#2f5d55")
for _ in range(28):
    yy, zz = random.uniform(wy0 + 0.1, wy1 - 0.1), random.uniform(3.6, wz1 - 0.1)
    sx, sy = P(0.02, yy, zz)
    out.append(f'<circle cx="{sx:.0f}" cy="{sy:.0f}" r="{random.uniform(1.2, 2.6):.1f}" fill="#fff" opacity="0.85"/>')
out.append(f'<polyline points="{pts((0.03, (wy0 + wy1) / 2, wz0), (0.03, (wy0 + wy1) / 2, wz1))}" stroke="{WHITE}" stroke-width="7"/>')
out.append(f'<polyline points="{pts((0.03, wy0, (wz0 + wz1) / 2 + 0.4), (0.03, wy1, (wz0 + wz1) / 2 + 0.4))}" stroke="{WHITE}" stroke-width="6"/>')
poly(pts((0.04, wy0 + 0.3, wz1 - 0.2), (0.04, wy0 + 0.9, wz1 - 0.2), (0.04, wy0 + 0.2, wz0 + 1.2), (0.04, wy0 + 0.0, wz0 + 1.6)), "#ffffff", 'opacity="0.18"')
box(0, wy0 - 0.35, wz0 - 0.35, 0.4, wy1 - wy0 + 0.7, 0.15, WHITE)
# a little cactus and a flask on the sill
cylinder(0.2, 4.2, wz0 - 0.2, 0.13, 0.18, "#f08a96")
cx_, cy_ = P(0.2, 4.2, wz0 - 0.02)
out.append(f'<rect x="{cx_ - 5:.0f}" y="{cy_ - 22:.0f}" width="10" height="22" rx="5" fill="#5fae7d"/><rect x="{cx_ + 3:.0f}" y="{cy_ - 16:.0f}" width="7" height="10" rx="3.5" fill="#5fae7d"/>')
erlenmeyer(0.2, 7.0, wz0 - 0.2, 0.55, "#ff9fc6", 0.6)

# safety poster on the left wall: goggles, so the room teaches a lab habit
gx, gy = P(0.02, 2.7, 5.6)
out.append(f'<g transform="matrix(1 -0.5 0 1 {gx:.1f} {gy:.1f})">'
           f'<rect x="0" y="0" width="70" height="86" rx="5" fill="#fffaf2" stroke="#b7aee0" stroke-width="4"/>'
           f'<rect x="10" y="28" width="22" height="16" rx="7" fill="#9cc2ff" stroke="#3d3550" stroke-width="2.5"/>'
           f'<rect x="38" y="28" width="22" height="16" rx="7" fill="#9cc2ff" stroke="#3d3550" stroke-width="2.5"/>'
           f'<path d="M32,36 h6 M10,36 h-6 M60,36 h6" stroke="#3d3550" stroke-width="2.5"/>'
           f'<rect x="12" y="58" width="46" height="5" rx="2" fill="#c8b6a0"/><rect x="18" y="68" width="34" height="5" rx="2" fill="#c8b6a0"/>'
           f'<text x="35" y="18" text-anchor="middle" font-size="11" font-weight="800" fill="#6f63b8">ATENȚIE</text></g>')

# ---------- right wall: sign, periodic table, shelf with reagent bottles ----------
on_rwall(0.7, 6.3, f'<g transform="scale(0.85)">'
         f'<rect x="0" y="0" width="210" height="56" rx="14" fill="{WHITE}" stroke="#a9a3ee" stroke-width="4"/>'
         f'<text x="128" y="37" text-anchor="middle" font-size="24" font-weight="800" fill="#5d56a8">Laborator</text>'
         f'<g transform="translate(12,8)"><path d="M12,2 h12 v12 l11,22 q2,4 -2,4 h-30 q-4,0 -2,-4 l11,-22Z" fill="#fff" stroke="#5d56a8" stroke-width="3" stroke-linejoin="round"/>'
         f'<path d="M6,30 l5,-10 h14 l5,10 q1,3 -2,3 h-20 q-3,0 -2,-3Z" fill="{MINT}"/></g></g>')
# periodic table: grid of tiny coloured squares in the real 18-column shape (first 4 rows)
cells = []
rows = [(0, [0, 17]), (1, [0, 1] + list(range(12, 18))), (2, [0, 1] + list(range(12, 18))), (3, list(range(18)))]
cols = {0: "#f2b8c3", 1: "#f6c859", 17: "#9cc2ff", 16: "#8fd0c0"}
for r, cs in rows:
    for c in cs:
        col = cols.get(c, "#c9c3ea" if c >= 12 else "#ffd9a8")
        if (r, c) in ((1, 13), (1, 14), (1, 15)):  # C, N, O: the ones that matter in organic chemistry
            col = "#6f63b8" if c == 13 else "#a9a3ee"
        cells.append(f'<rect x="{8 + c * 9}" y="{18 + r * 10}" width="8" height="9" rx="1.5" fill="{col}"/>')
on_rwall(5.4, 5.35, f'<g transform="scale(0.8)"><rect x="0" y="0" width="178" height="66" rx="5" fill="#fffaf2" stroke="#d9b98d" stroke-width="4"/>'
         f'<text x="89" y="13" text-anchor="middle" font-size="9" font-weight="800" fill="#8a7b8c">TABELUL PERIODIC</text>{"".join(cells)}</g>')
# wall shelf above the bench with reagent bottles (painter's order: left to right)
box(5.0, 0, 3.25, 3.4, 0.55, 0.1, WHITE)
for i, c in enumerate(["#8a5a3c", "#f08a96", "#9cc2ff", "#8a5a3c", "#c9a0e6", "#f6c859", "#8fd0c0"]):
    bottle(5.3 + i * 0.47, 0.3, 3.35, c, 0.85)

# fairy lights along the top of both walls (same garland as the clinic)
colors = ["#ffd36e", "#ff8a8a", "#8ee6c8", "#9cc2ff", "#ffb4e1"]
def garland(p_at, n_loops, length):
    pts_, k = [], 0
    steps = n_loops * 10
    for i in range(steps + 1):
        t = i / steps
        pts_.append((t * length, 0.35 * math.sin(math.pi * ((t * n_loops) % 1))))
    line = " ".join(f"{a:.1f},{b:.1f}" for a, b in (P(*p_at(s, z)) for s, z in pts_))
    out.append(f'<polyline points="{line}" fill="none" stroke="#2f5d45" stroke-width="2.2"/>')
    for i, (s, sag) in enumerate(pts_):
        if i % 3 == 1:
            bx, by = P(*p_at(s, sag))
            c = colors[k % len(colors)]
            out.append(f'<circle class="bec b{k % 3}" cx="{bx:.1f}" cy="{by + 4:.1f}" r="11" fill="{c}" opacity="0.35" filter="url(#blur2)"/>')
            out.append(f'<circle cx="{bx:.1f}" cy="{by + 4:.1f}" r="4.2" fill="{c}"/>')
            k += 1
garland(lambda s, sag: (0.05, s, WALL_H - 0.25 - sag), 5, ROOM)
garland(lambda s, sag: (s, 0.05, WALL_H - 0.25 - sag), 5, ROOM)

# ---------- floor mat with a hexagon (benzene-like ring, molecule pattern) ----------
floor_ellipse(6.2, 6.0, 0.01, 2.6, "#e6e1f7", 'stroke="#c9c0ec" stroke-width="5"')
floor_ellipse(6.2, 6.0, 0.01, 1.9, "none", 'stroke="#c9c0ec" stroke-width="3" stroke-dasharray="8 8"')
hx = [(6.2 + 1.1 * math.cos(a), 6.0 + 1.1 * math.sin(a), 0.01) for a in (math.pi / 3 * i + math.pi / 6 for i in range(6))]
out.append(f'<polygon points="{pts(*hx)}" fill="none" stroke="#d3cbf0" stroke-width="6" stroke-linejoin="round"/>')
for p in hx:
    sx, sy = P(*p)
    out.append(f'<ellipse cx="{sx:.1f}" cy="{sy:.1f}" rx="11" ry="6" fill="#d3cbf0"/>')
out.append(f'<polygon points="{pts((0, 3.6, 0), (0, 7.6, 0), (3.2, 8.6, 0), (3.2, 4.6, 0))}" fill="#dfe8ff" opacity="0.18"/>')

# ---------- objects, back to front ----------

# --- Christmas tree made of stacked flasks, in the back corner ---
tx, ty = 1.3, 1.3
floor_ellipse(tx, ty, 0, 1.0, "#000", 'opacity="0.12"')
box(tx - 0.7, ty - 0.7, 0, 1.4, 1.4, 0.35, "#e3c08f", top="#efd3a8")   # wooden crate as a stand
greens = ["#4f9a63", "#5fae7d", "#3f8a5c", "#6cc08a"]
layout = [(-1.5, 0, 1.0), (-0.5, 0, 1.0), (0.5, 0, 1.0), (1.5, 0, 1.0), (-1.0, 1, 0.95), (0, 1, 0.95), (1.0, 1, 0.95), (-0.5, 2, 0.9), (0.5, 2, 0.9), (0, 3, 0.85)]
bx0, by0 = P(tx, ty, 0.35)
for i, (cx, row, s) in enumerate(layout):
    # flasks are stacked in screen space: each row sits on the one below
    fx_, fy_ = bx0 + cx * 25, by0 - row * 40
    h, wb, wn = 42 * s, 13 * s, 4 * s
    c = greens[i % len(greens)]
    out.append(f'<path d="M{fx_ - wn:.1f},{fy_ - h:.1f} L{fx_ - wn:.1f},{fy_ - h * 0.6:.1f} L{fx_ - wb:.1f},{fy_:.1f} L{fx_ + wb:.1f},{fy_:.1f} L{fx_ + wn:.1f},{fy_ - h * 0.6:.1f} L{fx_ + wn:.1f},{fy_ - h:.1f} Z" '
               f'fill="{c}" stroke="#2a6043" stroke-width="1.6" stroke-linejoin="round"/>'
               f'<path d="M{fx_ - wb * 0.5:.1f},{fy_ - 4:.1f} L{fx_ - wn * 0.4:.1f},{fy_ - h * 0.55:.1f}" stroke="#fff" stroke-width="2" opacity="0.5" stroke-linecap="round"/>')
orn = [(-38, -8, RED), (12, -14, GOLD), (40, -6, "#7ec8f0"), (-14, -52, "#ff9fc6"), (26, -50, RED), (0, -92, "#7ec8f0")]
for ox, oy, c in orn:
    out.append(f'<circle cx="{bx0 + ox:.0f}" cy="{by0 + oy:.0f}" r="5.5" fill="{c}" stroke="#00000022"/>')
sy_top = by0 - 3 * 40 - 46
star = []
for i in range(10):
    a = -math.pi / 2 + i * math.pi / 5
    r = 17 if i % 2 == 0 else 7.5
    star.append(f"{bx0 + r * math.cos(a):.1f},{sy_top + r * math.sin(a):.1f}")
out.append(f'<circle class="bec b1" cx="{bx0:.0f}" cy="{sy_top:.0f}" r="36" fill="url(#glow)"/>')
out.append(f'<polygon points="{" ".join(star)}" fill="{GOLD}" stroke="#e0a63a" stroke-width="2"/>')

# --- three gas cylinders chained to the left wall (the cases talk about butelii) ---
for i, (cy_, c, cap) in enumerate(((2.75, "#9cc2ff", "#5d7fb8"), (3.25, "#f2b8c3", "#c26b7d"), (3.75, "#f6c859", "#c99a35"))):
    floor_ellipse(0.55, cy_, 0, 0.3, "#000", 'opacity="0.12"')
    cylinder(0.55, cy_, 0, 0.22, 2.0, c)
    cylinder(0.55, cy_, 2.0, 0.09, 0.22, cap)
lx_, ly_ = P(0.55, 2.75, 1.4)
rx_, ry_ = P(0.55, 3.75, 1.4)
out.append(f'<path d="M{lx_ - 12:.0f},{ly_:.0f} Q{(lx_ + rx_) / 2:.0f},{(ly_ + ry_) / 2 + 14:.0f} {rx_ + 12:.0f},{ry_:.0f}" stroke="#8a93a0" stroke-width="3" fill="none" stroke-dasharray="5 3"/>')

# --- the lab bench along the right wall ---
bx_, by_, bh = 2.4, 0.15, 1.5
floor_ellipse(5.6, 1.1, 0, 2.6, "#000", 'opacity="0.07"')
box(bx_, by_, 0, 6.0, 1.35, bh - 0.14, WHITE)
for k in range(4):        # cabinet doors with handles on the room-facing side
    a = bx_ + 0.15 + k * 1.48
    poly(pts((a, by_ + 1.36, 0.15), (a + 1.3, by_ + 1.36, 0.15), (a + 1.3, by_ + 1.36, bh - 0.3), (a, by_ + 1.36, bh - 0.3)), "#eef0ec", 'stroke="#d5dad6" stroke-width="2"')
    out.append(f'<polyline points="{pts((a + 0.45, by_ + 1.37, bh - 0.45), (a + 0.85, by_ + 1.37, bh - 0.45))}" stroke="#9aa8a4" stroke-width="3" stroke-linecap="round"/>')
box(bx_ - 0.05, by_ - 0.05, bh - 0.14, 6.1, 1.45, 0.14, SLATE, top="#5b6b82")
Z = bh
# Bunsen burner with a flickering blue flame
cylinder(bx_ + 0.6, by_ + 0.75, Z, 0.25, 0.06, "#8a93a0")
cylinder(bx_ + 0.6, by_ + 0.75, Z + 0.06, 0.06, 0.55, "#b6bec9")
fx_, fy_ = P(bx_ + 0.6, by_ + 0.75, Z + 0.61)
out.append(f'<path class="flacara" d="M{fx_:.1f},{fy_ - 34:.1f} C{fx_ + 9:.1f},{fy_ - 18:.1f} {fx_ + 7:.1f},{fy_:.1f} {fx_:.1f},{fy_:.1f} C{fx_ - 7:.1f},{fy_:.1f} {fx_ - 9:.1f},{fy_ - 18:.1f} {fx_:.1f},{fy_ - 34:.1f}Z" fill="url(#flame)"/>')
# test-tube rack with coloured tubes (the "samples" of the day sit here)
box(bx_ + 1.25, by_ + 0.45, Z, 1.3, 0.5, 0.12, "#e3c08f")
box(bx_ + 1.25, by_ + 0.45, Z + 0.45, 1.3, 0.5, 0.08, "#e3c08f")
for i, c in enumerate(["#ff9fc6", "#9cc2ff", "#f6c859", "#8fd0c0", "#c9a0e6"]):
    tx_, ty_ = P(bx_ + 1.42 + i * 0.24, by_ + 0.7, Z + 0.1)
    out.append(f'<rect x="{tx_ - 4:.1f}" y="{ty_ - 38:.1f}" width="8" height="40" rx="4" fill="#eaf6fb" fill-opacity="0.5" stroke="#7d93a6" stroke-width="1.3"/>'
               f'<rect x="{tx_ - 3:.1f}" y="{ty_ - 18 + (i % 3) * 3:.1f}" width="6" height="{19 - (i % 3) * 3:.1f}" rx="3" fill="{c}"/>')
box(bx_ + 1.25, by_ + 0.85, Z + 0.45, 1.3, 0.1, 0.08, "#d6b27f")
# Erlenmeyer flasks: one bubbling (class bula-lab for the CSS)
erlenmeyer(bx_ + 3.0, by_ + 0.85, Z, 1.0, "#a9e8b8", 0.55, "bula-lab")
erlenmeyer(bx_ + 3.55, by_ + 0.55, Z, 0.75, "#c9a0e6", 0.45)
# bubbles above the bubbling flask
ex_, ey_ = P(bx_ + 3.0, by_ + 0.85, Z)
for i, (dx, dy, r) in enumerate(((0, -54, 3.5), (5, -64, 2.6), (-3, -74, 2.2))):
    out.append(f'<circle class="fum f{i}" cx="{ex_ + dx:.1f}" cy="{ey_ + dy:.1f}" r="{r}" fill="#ffffff" opacity="0.8"/>')
# molecule model (ball and stick): ethene, C=C with four H
mx_, my_ = P(bx_ + 4.25, by_ + 0.7, Z + 0.45)
out.append(f'<g transform="translate({mx_:.0f},{my_:.0f})">'
           f'<path d="M-12,-2 L12,2 M-12,2 L12,6" stroke="#8a93a0" stroke-width="3"/>'
           f'<path d="M-12,0 L-26,-14 M-12,0 L-24,14 M12,4 L26,-10 M12,4 L24,18" stroke="#8a93a0" stroke-width="3"/>'
           f'<circle cx="-12" cy="0" r="9" fill="#3d3550"/><circle cx="12" cy="4" r="9" fill="#3d3550"/>'
           f'<circle cx="-15" cy="-3" r="3" fill="#fff" opacity="0.4"/><circle cx="9" cy="1" r="3" fill="#fff" opacity="0.4"/>'
           f'<circle cx="-26" cy="-14" r="6" fill="#ffffff" stroke="#c3cbd4"/><circle cx="-24" cy="14" r="6" fill="#ffffff" stroke="#c3cbd4"/>'
           f'<circle cx="26" cy="-10" r="6" fill="#ffffff" stroke="#c3cbd4"/><circle cx="24" cy="18" r="6" fill="#ffffff" stroke="#c3cbd4"/></g>')
cylinder(bx_ + 4.25, by_ + 0.7, Z, 0.05, 0.3, "#c3cbd4")
# digital balance
box(bx_ + 4.8, by_ + 0.35, Z, 0.9, 0.8, 0.18, "#e9ecef")
poly(pts((bx_ + 4.9, by_ + 1.16, Z + 0.03), (bx_ + 5.6, by_ + 1.16, Z + 0.03), (bx_ + 5.6, by_ + 1.16, Z + 0.15), (bx_ + 4.9, by_ + 1.16, Z + 0.15)), "#1d3b3a")
dx_, dy_ = P(bx_ + 5.25, by_ + 1.16, Z + 0.09)
out.append(f'<text x="{dx_:.0f}" y="{dy_ + 3:.0f}" text-anchor="middle" font-size="9" font-weight="800" fill="#6ff2c4" transform="skewY(26.6) translate(0 {-dx_ * math.tan(math.radians(26.6)):.1f})">0,00 g</text>')
cylinder(bx_ + 5.25, by_ + 0.75, Z + 0.18, 0.3, 0.04, "#c3cbd4")

# --- fume hood (nișa) at the far end of the bench ---
hx0, hy0 = 8.55, 0.1
floor_ellipse(9.2, 1.0, 0, 1.0, "#000", 'opacity="0.1"')
box(hx0, hy0, 0, 1.4, 1.6, 4.9, WHITE)
poly(pts((hx0 + 0.12, hy0 + 1.61, 1.55), (hx0 + 1.28, hy0 + 1.61, 1.55), (hx0 + 1.28, hy0 + 1.61, 3.9), (hx0 + 0.12, hy0 + 1.61, 3.9)), "url(#hoodglow)", 'stroke="#9fb7b0" stroke-width="3"')
erlenmeyer(hx0 + 0.7, hy0 + 1.2, 1.6, 0.8, "#f6c859", 0.5)
poly(pts((hx0 + 0.2, hy0 + 1.62, 3.7), (hx0 + 0.45, hy0 + 1.62, 3.7), (hx0 + 0.25, hy0 + 1.62, 2.2), (hx0 + 0.12, hy0 + 1.62, 2.4)), "#ffffff", 'opacity="0.45"')
out.append(f'<polyline points="{pts((hx0 + 0.12, hy0 + 1.63, 2.6), (hx0 + 1.28, hy0 + 1.63, 2.6))}" stroke="#9fb7b0" stroke-width="4"/>')
poly(pts((hx0, hy0 + 1.61, 4.2), (hx0 + 1.4, hy0 + 1.61, 4.2), (hx0 + 1.4, hy0 + 1.61, 4.75), (hx0, hy0 + 1.61, 4.75)), MINT)
cylinder(hx0 + 0.7, hy0 + 0.6, 4.9, 0.3, 1.1, "#d5dbe0")                   # exhaust duct
lb = P(hx0 + 1.0, hy0 + 1.62, 1.1)
out.append(f'<circle class="bec b2" cx="{lb[0]:.0f}" cy="{lb[1]:.0f}" r="5" fill="#6ff2c4"/>')

# --- low cabinet under the window, with a wreath and a jar of candy canes ---
ux, uy = 0.15, 4.5
floor_ellipse(0.8, 5.8, 0, 1.2, "#000", 'opacity="0.08"')
box(ux, uy, 0, 1.1, 2.6, 1.45, WHITE)
for k in range(2):
    a = uy + 0.12 + k * 1.22
    poly(pts((ux + 1.11, a, 0.15), (ux + 1.11, a + 1.12, 0.15), (ux + 1.11, a + 1.12, 1.3), (ux + 1.11, a, 1.3)), "#eef0ec", 'stroke="#d5dad6" stroke-width="2"')
    kx, ky = P(ux + 1.12, a + (0.95 if k == 0 else 0.17), 0.75)
    out.append(f'<circle cx="{kx:.0f}" cy="{ky:.0f}" r="4" fill="#9aa8a4"/>')
box(ux - 0.03, uy - 0.03, 1.45, 1.16, 2.66, 0.08, SLATE, top="#5b6b82")
bottle(ux + 0.55, uy + 0.5, 1.53, "#8a5a3c", 0.9)
bottle(ux + 0.55, uy + 0.95, 1.53, "#9cc2ff", 0.9)
# jar of candy canes
jx, jy = P(ux + 0.55, uy + 1.9, 1.53)
out.append(f'<rect x="{jx - 14:.0f}" y="{jy - 34:.0f}" width="28" height="34" rx="6" fill="#e9f6fb" fill-opacity="0.6" stroke="#7d93a6" stroke-width="1.5"/>')
for i, dx in enumerate((-7, 0, 7)):
    out.append(f'<path d="M{jx + dx:.0f},{jy - 4:.0f} V{jy - 44:.0f} q0,-8 7,-8 q7,0 7,8" stroke="{RED}" stroke-width="4" fill="none" stroke-linecap="round" stroke-dasharray="4 3"/>')

# --- round lab stool in front of the bench ---
st = (5.6, 3.2)
floor_ellipse(*st, 0, 0.55, "#000", 'opacity="0.1"')
cylinder(*st, 0, 0.07, 0.95, "#b3bcbb")
floor_ellipse(*st, 0.05, 0.36, "#b3bcbb")
cylinder(*st, 0.95, 0.45, 0.18, "#a9a3ee", top="#c3bff3")

# --- monstera in the front-left corner (the clinic has one too) ---
pc = (0.9, 9.1)
floor_ellipse(*pc, 0, 0.75, "#000", 'opacity="0.12"')
cylinder(*pc, 0, 0.55, 0.9, "#e8e2d6")
floor_ellipse(*pc, 0.9, 0.48, "#6b4f3a")
lx_, ly_ = P(*pc, 0.9)
for ox, oy, rot in [(-38, -70, -30), (30, -80, 25), (-5, -110, -5), (-55, -30, -60), (50, -40, 55), (12, -55, 10)]:
    out.append(f'<path d="M{lx_:.0f},{ly_:.0f} Q{lx_ + ox * 0.4:.0f},{ly_ + oy * 0.6:.0f} {lx_ + ox:.0f},{ly_ + oy:.0f}" stroke="#3c7a4f" stroke-width="3" fill="none"/>')
    out.append(f'<g transform="translate({lx_ + ox:.0f},{ly_ + oy:.0f}) rotate({rot})"><path d="M0,-28 C26,-24 30,10 0,24 C-30,10 -26,-24 0,-28Z" fill="#4f9a63" stroke="#3c7a4f" stroke-width="2"/>'
               f'<path d="M0,-24 L0,20 M0,-8 L-14,-14 M0,2 L14,-4 M0,10 L-12,6" stroke="#3c7a4f" stroke-width="2" opacity="0.7"/></g>')

out.append("</svg>")
dst = pathlib.Path(__file__).resolve().parent.parent / "assets" / "laborator.svg"
dst.write_text("\n".join(out), encoding="utf-8")
print("ok", dst, len(out))

# ---------- Muffy and Maria in the lab: the same sprites, wearing safety goggles ----------
# Lenses are see-through (fill-opacity), so the eyes stay visible behind them.
def goggles(cx1, cx2, cy, w, h, strap_l, strap_r, stroke):
    return f"""  <!-- LAB GOGGLES over the eyes (added by tools/lab_room.py) -->
  <g>
    <path d="M{strap_l},{cy} L{cx1 - w / 2},{cy} M{cx2 + w / 2},{cy} L{strap_r},{cy}" stroke="#6f63b8" stroke-width="{stroke * 1.6:.0f}" stroke-linecap="round"/>
    <rect x="{cx1 - w / 2}" y="{cy - h / 2}" width="{w}" height="{h}" rx="{h * 0.42:.0f}" fill="#bfe3f5" fill-opacity="0.35" stroke="#4f4791" stroke-width="{stroke}"/>
    <rect x="{cx2 - w / 2}" y="{cy - h / 2}" width="{w}" height="{h}" rx="{h * 0.42:.0f}" fill="#bfe3f5" fill-opacity="0.35" stroke="#4f4791" stroke-width="{stroke}"/>
    <path d="M{cx1 + w / 2},{cy - h * 0.1:.0f} L{cx2 - w / 2},{cy - h * 0.1:.0f}" stroke="#4f4791" stroke-width="{stroke}"/>
    <path d="M{cx1 - w * 0.32:.0f},{cy - h * 0.22:.0f} q{w * 0.12:.0f},-{h * 0.14:.0f} {w * 0.28:.0f},-{h * 0.1:.0f} M{cx2 - w * 0.32:.0f},{cy - h * 0.22:.0f} q{w * 0.12:.0f},-{h * 0.14:.0f} {w * 0.28:.0f},-{h * 0.1:.0f}" stroke="#fff" stroke-width="{stroke * 0.8:.0f}" fill="none" stroke-linecap="round" opacity="0.9"/>
  </g>
"""

def with_goggles(src_name, dst_name, marker, g):
    src = (dst.parent / src_name).read_text(encoding="utf-8")
    assert marker in src, f"{src_name} changed: find a new place for the goggles"
    (dst.parent / dst_name).write_text(src.replace(marker, g + marker, 1), encoding="utf-8")
    print("ok", dst_name)

# Muffy's eyes are at (322, 418) and (458, 418); Maria's at (344, 320) and (436, 320)
with_goggles("muffy.svg", "muffy_lab.svg", "  <!-- RAISED PAW", goggles(322, 458, 416, 104, 96, 236, 544, 7))
with_goggles("maria.svg", "maria_lab.svg", "  <!-- HAIR, top", goggles(344, 436, 320, 84, 66, 272, 508, 5))
