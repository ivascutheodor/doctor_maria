"""Generates concept/clinic_room.svg: a 2.5D isometric "miniature room" clinic.

Isometric math: a 3D point (x, y, z) in room units becomes a 2D screen point:
    sx = OX + (x - y) * U
    sy = OY + (x + y) * U / 2 - z * ZU
x runs toward the lower right, y toward the lower left, z straight up.
The 2:1 ratio (U across, U/2 down) is the classic "pixel art" isometric angle.
"""
import math, random

U = 48          # screen pixels per room unit, horizontally
ZU = 54         # screen pixels per room unit, vertically
OX, OY = 600, 560   # where the back corner of the floor (0,0,0) lands
W, H = 1200, 1120
ROOM = 10       # the room is 10 x 10 units
WALL_H = 7

out = []

def P(x, y, z=0):
    return (OX + (x - y) * U, OY + (x + y) * U / 2 - z * ZU)

def pts(*p3):
    return " ".join(f"{a:.1f},{b:.1f}" for a, b in (P(*p) for p in p3))

def shade(hexc, f):
    """f < 1 darkens, f > 1 lightens (toward white)."""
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
    """An axis-aligned box. Only the 3 faces facing the camera are drawn:
    top (+z), left-front (+y) and right-front (+x)."""
    o = OUTLINE if outline else ""
    poly(pts((x, y + dy, z), (x + dx, y + dy, z), (x + dx, y + dy, z + dz), (x, y + dy, z + dz)), shade(c, 0.86), o)
    poly(pts((x + dx, y, z), (x + dx, y + dy, z), (x + dx, y + dy, z + dz), (x + dx, y, z + dz)), shade(c, 0.74), o)
    poly(pts((x, y, z + dz), (x + dx, y, z + dz), (x + dx, y + dy, z + dz), (x, y + dy, z + dz)), top or c, o)

def floor_ellipse(cx, cy, z, r, fill, extra=""):
    sx, sy = P(cx, cy, z)
    out.append(f'<ellipse cx="{sx:.1f}" cy="{sy:.1f}" rx="{r * U * 1.0:.1f}" ry="{r * U * 0.5:.1f}" fill="{fill}" {extra}/>')

def cylinder(cx, cy, z, r, h, c, top=None):
    """Vertical cylinder: side band + top ellipse."""
    x0, y0 = P(cx, cy, z)
    x1, y1 = P(cx, cy, z + h)
    rx, ry = r * U, r * U * 0.5
    gid = f"cyl{len(out)}"
    out.append(f'<defs><linearGradient id="{gid}" x1="0" x2="1"><stop offset="0" stop-color="{shade(c, 0.92)}"/>'
               f'<stop offset="0.55" stop-color="{shade(c, 0.8)}"/><stop offset="1" stop-color="{shade(c, 0.66)}"/></linearGradient></defs>')
    out.append(f'<path d="M{x0 - rx:.1f},{y0:.1f} A{rx:.1f},{ry:.1f} 0 0 0 {x0 + rx:.1f},{y0:.1f} L{x1 + rx:.1f},{y1:.1f} '
               f'A{rx:.1f},{ry:.1f} 0 0 1 {x1 - rx:.1f},{y1:.1f} Z" fill="url(#{gid})" {OUTLINE}/>')
    out.append(f'<ellipse cx="{x1:.1f}" cy="{y1:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{top or c}" {OUTLINE}/>')

def lwall_rect(y0, y1, z0, z1, fill, x=0.02, extra=""):
    """A flat rectangle painted on the left wall (the plane x = 0)."""
    poly(pts((x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)), fill, extra)

def rwall_rect(x0, x1, z0, z1, fill, y=0.02, extra=""):
    """A flat rectangle painted on the right wall (the plane y = 0)."""
    poly(pts((x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)), fill, extra)

random.seed(7)

# ---------- palette ----------
SAGE = "#a9c4a6"       # left wall
POWDER = "#b9d3df"     # right wall
WOOD = "#e9c99c"       # floor
WHITE = "#f7f5f0"
MINT = "#8fd0c0"
PINK = "#f2b8c3"
RED = "#d9535f"
GOLD = "#f6c859"
TREE = "#3f8a5c"

out.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Nunito, \'Trebuchet MS\', \'DejaVu Sans\', sans-serif">')
out.append("""<defs>
  <radialGradient id="bg" cx="50%" cy="45%" r="75%">
    <stop offset="0" stop-color="#3b4a86"/><stop offset="1" stop-color="#1c2246"/>
  </radialGradient>
  <linearGradient id="night" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#1f2b5c"/><stop offset="1" stop-color="#5a6aa8"/>
  </linearGradient>
  <radialGradient id="glow" cx="50%" cy="50%" r="50%">
    <stop offset="0" stop-color="#ffe9a8" stop-opacity="0.55"/><stop offset="1" stop-color="#ffe9a8" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="warm" cx="35%" cy="35%" r="70%">
    <stop offset="0" stop-color="#ffe2a8" stop-opacity="0.10"/><stop offset="1" stop-color="#fff2cf" stop-opacity="0"/>
  </radialGradient>
  <filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="6"/></filter>
  <filter id="blur2"><feGaussianBlur stdDeviation="2"/></filter>
</defs>""")

# ---------- background: night sky with falling snow ----------
out.append(f'<rect width="{W}" height="{H}" fill="url(#bg)"/>')
for _ in range(140):
    x, y, r = random.uniform(0, W), random.uniform(0, H), random.uniform(1, 3.4)
    out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="#fff" opacity="{random.uniform(0.25, 0.8):.2f}"/>')

# soft shadow under the whole diorama
fx, fy = P(ROOM / 2, ROOM / 2, -0.6)
out.append(f'<ellipse cx="{fx:.0f}" cy="{fy + 30:.0f}" rx="560" ry="150" fill="#0d1230" opacity="0.45" filter="url(#soft)"/>')

# ---------- floor slab (thickness shows it's a "miniature") ----------
T = 0.55
poly(pts((0, ROOM, -T), (ROOM, ROOM, -T), (ROOM, ROOM, 0), (0, ROOM, 0)), "#c9a57a")
poly(pts((ROOM, 0, -T), (ROOM, ROOM, -T), (ROOM, ROOM, 0), (ROOM, 0, 0)), "#a8845c")
poly(pts((0, 0, 0), (ROOM, 0, 0), (ROOM, ROOM, 0), (0, ROOM, 0)), WOOD)
# planks run along x; seams every 0.8 units along y, staggered end joints
for i in range(1, 13):
    y = i * 0.8
    if y >= ROOM: break
    out.append(f'<polyline points="{pts((0, y, 0), (ROOM, y, 0))}" stroke="#c9a173" stroke-width="1.3" opacity="0.6" fill="none"/>')
    for j in range(4):
        x = (j * 2.7 + (i % 3) * 0.9) % ROOM
        out.append(f'<polyline points="{pts((x, y - 0.8, 0), (x, y, 0))}" stroke="#c9a173" stroke-width="1.1" opacity="0.5" fill="none"/>')

# ---------- walls ----------
WT = 0.45   # wall thickness
# left wall: interior face, then wainscot band (modern 2-tone wall)
poly(pts((0, 0, 0), (0, ROOM, 0), (0, ROOM, WALL_H), (0, 0, WALL_H)), SAGE)
poly(pts((0, 0, 0), (0, ROOM, 0), (0, ROOM, 2), (0, 0, 2)), shade(SAGE, 0.86))
out.append(f'<polyline points="{pts((0.01, 0, 2), (0.01, ROOM, 2))}" stroke="{WHITE}" stroke-width="5" fill="none"/>')
poly(pts((0, 0, 0), (ROOM, 0, 0), (ROOM, 0, WALL_H), (0, 0, WALL_H)), POWDER)
poly(pts((0, 0, 0), (ROOM, 0, 0), (ROOM, 0, 2), (0, 0, 2)), shade(POWDER, 0.86))
out.append(f'<polyline points="{pts((0, 0.01, 2), (ROOM, 0.01, 2))}" stroke="{WHITE}" stroke-width="5" fill="none"/>')
# baseboards
lwall_rect(0, ROOM, 0, 0.18, WHITE)
rwall_rect(0, ROOM, 0, 0.18, WHITE)
# wall thickness (top edges + cut ends), drawn as boxes
box(-WT, -WT, -T, WT, ROOM + WT, WALL_H + T, "#efe9df", outline=False, top="#fbf8f2")
box(0, -WT, -T, ROOM, WT, WALL_H + T, "#efe9df", outline=False, top="#fbf8f2")
# redraw interior faces on top (the boxes above overlap them slightly)
poly(pts((0, 0, 2), (0, ROOM, 2), (0, ROOM, WALL_H), (0, 0, WALL_H)), SAGE)
poly(pts((0, 0, 0), (0, ROOM, 0), (0, ROOM, 2), (0, 0, 2)), shade(SAGE, 0.86))
poly(pts((0, 0, 2), (ROOM, 0, 2), (ROOM, 0, WALL_H), (0, 0, WALL_H)), POWDER)
poly(pts((0, 0, 0), (ROOM, 0, 0), (ROOM, 0, 2), (0, 0, 2)), shade(POWDER, 0.86))
out.append(f'<polyline points="{pts((0.01, 0, 2), (0.01, ROOM, 2))}" stroke="{WHITE}" stroke-width="5" fill="none"/>')
out.append(f'<polyline points="{pts((0, 0.01, 2), (ROOM, 0.01, 2))}" stroke="{WHITE}" stroke-width="5" fill="none"/>')
lwall_rect(0, ROOM, 0, 0.18, WHITE)
rwall_rect(0, ROOM, 0, 0.18, WHITE)
# corner shading
out.append(f'<polyline points="{pts((0, 0, 0), (0, 0, WALL_H))}" stroke="#000" stroke-opacity="0.12" stroke-width="6"/>')

# ---------- left wall: big window with a snowy night ----------
wy0, wy1, wz0, wz1 = 3.6, 7.6, 2.7, 6.1
lwall_rect(wy0 - 0.2, wy1 + 0.2, wz0 - 0.2, wz1 + 0.2, WHITE)
lwall_rect(wy0, wy1, wz0, wz1, "url(#night)")
# moon and snowy hills seen through the glass
mx, my = P(0.02, 6.6, 5.4)
out.append(f'<circle cx="{mx:.0f}" cy="{my:.0f}" r="15" fill="#fff6d8"/>')
poly(pts((0.02, wy0, wz0), (0.02, wy0, 3.4), (0.02, 4.6, 3.9), (0.02, 5.8, 3.3), (0.02, 6.8, 3.8), (0.02, wy1, 3.5), (0.02, wy1, wz0)), "#eef3ff")
for ty, tz in ((4.3, 3.75), (5.0, 3.55), (6.6, 3.6)):
    poly(pts((0.02, ty - 0.3, tz), (0.02, ty + 0.3, tz), (0.02, ty, tz + 0.9)), "#2f5d55")
for _ in range(28):
    yy, zz = random.uniform(wy0 + 0.1, wy1 - 0.1), random.uniform(3.6, wz1 - 0.1)
    sx, sy = P(0.02, yy, zz)
    out.append(f'<circle cx="{sx:.0f}" cy="{sy:.0f}" r="{random.uniform(1.2, 2.6):.1f}" fill="#fff" opacity="0.85"/>')
# window cross bars
out.append(f'<polyline points="{pts((0.03, (wy0 + wy1) / 2, wz0), (0.03, (wy0 + wy1) / 2, wz1))}" stroke="{WHITE}" stroke-width="7"/>')
out.append(f'<polyline points="{pts((0.03, wy0, (wz0 + wz1) / 2 + 0.4), (0.03, wy1, (wz0 + wz1) / 2 + 0.4))}" stroke="{WHITE}" stroke-width="6"/>')
# glass reflection
poly(pts((0.04, wy0 + 0.3, wz1 - 0.2), (0.04, wy0 + 0.9, wz1 - 0.2), (0.04, wy0 + 0.2, wz0 + 1.2), (0.04, wy0 + 0.0, wz0 + 1.6)), "#ffffff", 'opacity="0.18"')
# sill with snow, and frost in the corners
box(0, wy0 - 0.35, wz0 - 0.35, 0.4, wy1 - wy0 + 0.7, 0.15, WHITE)

# small round wall clock on left wall
cx_, cy_ = P(0.02, 1.9, 5.3)
out.append(f'<ellipse cx="{cx_:.0f}" cy="{cy_:.0f}" rx="20" ry="30" transform="rotate(-26 {cx_:.0f} {cy_:.0f})" fill="{WHITE}" stroke="#7aa59a" stroke-width="4"/>')
out.append(f'<path d="M{cx_:.0f},{cy_:.0f} l0,-16 M{cx_:.0f},{cy_:.0f} l9,8" stroke="#3d3550" stroke-width="2.5" stroke-linecap="round" transform="rotate(-26 {cx_:.0f} {cy_:.0f})"/>')

# ---------- right wall: clinic sign, framed licence, anatomy poster ----------
# sign "Clinica" with a heart + paw (wall-aligned using a skew transform)
sx0, sy0 = P(1.1, 0.02, 6.05)
# an affine transform that maps the flat sign onto the right wall plane:
# moving +1 in local x follows the wall (U, U/2), moving +1 in local y goes straight down
out.append(f'<g transform="matrix(1 0.5 0 1 {sx0:.1f} {sy0:.1f}) scale(0.82)">')
out.append(f'<rect x="0" y="0" width="170" height="56" rx="14" fill="{WHITE}" stroke="#8fc7b8" stroke-width="4"/>')
out.append(f'<text x="102" y="37" text-anchor="middle" font-size="25" font-weight="800" fill="#4a7f74">Clinica</text>')
out.append(f'<g transform="translate(10,12) scale(0.9)"><path d="M16,30 C-6,14 4,-2 16,8 C28,-2 38,14 16,30Z" fill="{RED}"/><rect x="13" y="7" width="6" height="16" fill="#fff"/><rect x="8" y="12" width="16" height="6" fill="#fff"/></g>')
out.append('</g>')
# Maria's framed medical licence: a wooden frame (a thin box on the wall) with the paper inside
box(1.3, 0, 3.2, 2.4, 0.12, 1.6, "#a8744a", outline=True)
s0 = P(1.42, 0.13, 4.62)
out.append(f'<g transform="matrix(1 0.5 0 1 {s0[0]:.1f} {s0[1]:.1f})" text-anchor="middle">'
           f'<rect x="0" y="0" width="104" height="75" fill="#fffaf0" stroke="#7d5232" stroke-width="1.5"/>'
           f'<rect x="4" y="4" width="96" height="67" fill="none" stroke="#d9b45f" stroke-width="1.6"/>'
           f'<text x="52" y="18" font-size="8.6" font-weight="800" letter-spacing="0.2" fill="#8a6a3a">LICENȚĂ DE MEDIC</text>'
           f'<text x="52" y="38" font-size="18" font-weight="900" fill="#4a7f74">Dr. Maria</text>'
           f'<path d="M20,45 H84 M20,51 H66" stroke="#d8cbb4" stroke-width="2.2" stroke-linecap="round"/>'
           # red seal with two ribbon tails, and Muffy's paw as the signature
           f'<path d="M78,56 l-4,11 l5,-3 l3,4 l1,-10 M84,56 l5,10 l-5,-2 l-3,4 l0,-10" fill="#c94d65"/>'
           f'<circle cx="81" cy="54" r="7" fill="{RED}" stroke="#b8405a" stroke-width="1.2"/>'
           f'<path d="M81,58 c-5,-3 -4,-7 -1.6,-7 q1.2,0 1.6,1.2 q.4,-1.2 1.6,-1.2 c2.4,0 3.4,4 -1.6,7Z" fill="#fff"/>'
           f'<g fill="#8a7b8c"><ellipse cx="24" cy="64" rx="3.4" ry="2.8"/><circle cx="19.6" cy="60.4" r="1.4"/><circle cx="22.6" cy="58.8" r="1.5"/><circle cx="25.8" cy="58.8" r="1.5"/><circle cx="28.6" cy="60.6" r="1.4"/></g></g>')
# anatomy poster: a simple heart diagram
pz = P(5.75, 0.02, 5.5)
out.append(f'<g transform="matrix(1 0.5 0 1 {pz[0]:.1f} {pz[1]:.1f})">'
           f'<rect x="0" y="0" width="74" height="96" rx="4" fill="#fffaf2" stroke="#d9b98d" stroke-width="4"/>'
           f'<path d="M37,74 C8,52 14,24 30,26 C34,26 37,30 37,34 C37,30 40,26 44,26 C60,24 66,52 37,74Z" fill="#e06b75"/>'
           f'<path d="M33,26 C33,14 30,10 26,8 M41,26 C42,16 46,12 52,11" stroke="#6c8fd6" stroke-width="5" fill="none" stroke-linecap="round"/>'
           f'<rect x="12" y="82" width="50" height="5" rx="2" fill="#c8b6a0"/></g>')

# fairy lights along the top of both walls (sagging garland with glowing bulbs)
colors = ["#ffd36e", "#ff8a8a", "#8ee6c8", "#9cc2ff", "#ffb4e1"]
def garland(p_at, n_loops, length):
    pts_ = []
    k = 0
    steps = n_loops * 10
    for i in range(steps + 1):
        t = i / steps
        sag = 0.35 * math.sin(math.pi * ((t * n_loops) % 1))
        pts_.append((t * length, sag))
    line = " ".join(f"{a:.1f},{b:.1f}" for a, b in (P(*p_at(s, z)) for s, z in pts_))
    out.append(f'<polyline points="{line}" fill="none" stroke="#2f5d45" stroke-width="2.2"/>')
    for i, (s, sag) in enumerate(pts_):
        if i % 3 == 1:
            bx, by = P(*p_at(s, sag))
            c = colors[k % len(colors)]; k += 1
            out.append(f'<circle cx="{bx:.1f}" cy="{by + 4:.1f}" r="11" fill="{c}" opacity="0.35" filter="url(#blur2)"/>')
            out.append(f'<circle cx="{bx:.1f}" cy="{by + 4:.1f}" r="4.2" fill="{c}"/>')
garland(lambda s, sag: (0.05, s, WALL_H - 0.25 - sag), 5, ROOM)
garland(lambda s, sag: (s, 0.05, WALL_H - 0.25 - sag), 5, ROOM)

# ---------- floor rug ----------
floor_ellipse(6.2, 6.0, 0.01, 2.6, "#f6dfe4", f'stroke="#e7b9c4" stroke-width="5"')
floor_ellipse(6.2, 6.0, 0.01, 1.9, "none", f'stroke="#e7b9c4" stroke-width="3" stroke-dasharray="8 8"')
# paw print in the middle of the rug
rx_, ry_ = P(6.2, 6.0, 0.01)
out.append(f'<g transform="translate({rx_:.0f},{ry_:.0f}) scale(1,0.5)" fill="#ecc0cb"><ellipse cx="0" cy="10" rx="26" ry="22"/><ellipse cx="-30" cy="-18" rx="10" ry="13"/><ellipse cx="-11" cy="-32" rx="10" ry="13"/><ellipse cx="11" cy="-32" rx="10" ry="13"/><ellipse cx="30" cy="-18" rx="10" ry="13"/></g>')
# warm light pool from the window
out.append(f'<polygon points="{pts((0, 3.6, 0), (0, 7.6, 0), (3.2, 8.6, 0), (3.2, 4.6, 0))}" fill="#dfe8ff" opacity="0.18"/>')

# ---------- objects, back to front (painter's algorithm) ----------

# --- Christmas tree in the back corner ---
tx, ty = 1.35, 1.35
floor_ellipse(tx, ty, 0, 1.1, "#000", 'opacity="0.12"')
cylinder(tx, ty, 0, 0.45, 0.55, "#d98c5f")        # pot
cylinder(tx, ty, 0.55, 0.12, 0.35, "#7a5236")     # trunk
bx, by = P(tx, ty, 0.8)
layers = [(0, 95, 120), (-80, 75, 100), (-150, 55, 80)]
for i, (dy, hw, hh) in enumerate(layers):
    y0 = by + dy
    out.append(f'<path d="M{bx - hw:.0f},{y0:.0f} Q{bx:.0f},{y0 + 22:.0f} {bx + hw:.0f},{y0:.0f} L{bx:.0f},{y0 - hh:.0f} Z" fill="{shade(TREE, 1 + i * 0.08)}" stroke="#2a6043" stroke-width="2"/>')
    out.append(f'<path d="M{bx:.0f},{y0 - hh:.0f} L{bx + hw:.0f},{y0:.0f} Q{bx + hw * 0.5:.0f},{y0 + 14:.0f} {bx:.0f},{y0 + 11:.0f} Z" fill="#000" opacity="0.12"/>')
# tinsel garland and baubles
for i, (dy, hw, hh) in enumerate(layers):
    y0 = by + dy
    out.append(f'<path d="M{bx - hw * 0.75:.0f},{y0 - 22:.0f} Q{bx:.0f},{y0 - 2:.0f} {bx + hw * 0.7:.0f},{y0 - 34:.0f}" stroke="{GOLD}" stroke-width="3" fill="none"/>')
orn = [(-60, -8, RED), (40, -14, "#7ec8f0"), (0, 6, GOLD), (-30, -90, "#ff9fc6"), (35, -80, RED), (-12, -150, "#7ec8f0"), (20, -170, GOLD), (70, -30, "#ff9fc6")]
for ox, oy, c in orn:
    out.append(f'<circle cx="{bx + ox:.0f}" cy="{by + oy:.0f}" r="8" fill="{c}" stroke="#00000022"/><circle cx="{bx + ox - 2.5:.0f}" cy="{by + oy - 2.5:.0f}" r="2.5" fill="#fff" opacity="0.7"/>')
# star
sy_top = by - 205
star = []
for i in range(10):
    a = -math.pi / 2 + i * math.pi / 5
    r = 20 if i % 2 == 0 else 9
    star.append(f"{bx + r * math.cos(a):.1f},{sy_top + r * math.sin(a):.1f}")
out.append(f'<circle cx="{bx:.0f}" cy="{sy_top:.0f}" r="40" fill="url(#glow)"/>')
out.append(f'<polygon points="{" ".join(star)}" fill="{GOLD}" stroke="#e0a63a" stroke-width="2"/>')
# presents under the tree (LEGO-like bricks too, because she loves LEGO)
box(2.15, 0.35, 0, 0.7, 0.7, 0.55, RED)
out.append(f'<polyline points="{pts((2.5, 0.35, 0.55), (2.5, 1.05, 0.55), (2.5, 1.05, 0))}" stroke="{GOLD}" stroke-width="4" fill="none"/>')
box(0.35, 2.2, 0, 0.8, 0.6, 0.45, "#7ec8f0")
out.append(f'<polyline points="{pts((0.35, 2.5, 0.45), (1.15, 2.5, 0.45), (1.15, 2.5, 0))}" stroke="#fff" stroke-width="4" fill="none"/>')
box(2.2, 1.35, 0, 0.55, 0.55, 0.32, "#ffd36e")            # a yellow LEGO brick
for sx_, sy_ in ((2.34, 1.49), (2.61, 1.49), (2.34, 1.76), (2.61, 1.76)):
    cylinder(sx_, sy_, 0.32, 0.08, 0.07, "#ffd36e")

# --- Muffy's pink cat bed, with Muffy asleep in it ---
cb = (3.0, 3.4)
floor_ellipse(*cb, 0, 0.95, "#000", 'opacity="0.12"')
cylinder(*cb, 0, 0.85, 0.32, PINK, top="#f8cdd6")
floor_ellipse(*cb, 0.32, 0.62, "#e79fb0")
mx, my = P(*cb, 0.42)
out.append(f'''<g transform="translate({mx:.0f},{my - 8:.0f})">
  <ellipse cx="0" cy="0" rx="40" ry="20" fill="#9a9aa3"/>
  <path d="M-36,4 C-30,22 30,24 38,4 C30,14 -20,16 -36,4Z" fill="#7d7d87"/>
  <path d="M28,-6 C44,-2 44,14 26,16" stroke="#8a8a94" stroke-width="9" fill="none" stroke-linecap="round"/>
  <ellipse cx="-16" cy="-6" rx="19" ry="15" fill="#a3a3ac"/>
  <path d="M-30,-16 L-28,-30 L-19,-19 Z M-12,-20 L-4,-31 L-3,-16 Z" fill="#9a9aa3"/>
  <path d="M-27,-18 L-26,-26 L-21,-20 Z M-9,-20 L-5,-27 L-5,-18 Z" fill="#f2b3bd"/>
  <ellipse cx="-17" cy="1" rx="9" ry="6" fill="#fbfbf8"/>
  <circle cx="-17" cy="-2" r="1.8" fill="#d98a96"/>
  <path d="M-26,-7 q3,2 6,0 M-13,-7 q3,2 6,0" stroke="#3d3550" stroke-width="1.6" fill="none" stroke-linecap="round"/>
  <path d="M-12,-17 l0,4 M-16,-17 l0,4 M-20,-17 l0,4" stroke="#6f6f79" stroke-width="1.6"/>
  <ellipse cx="-2" cy="10" rx="7" ry="4" fill="#fbfbf8"/>
  <text x="2" y="-30" font-size="16" font-weight="800" fill="#ffffff" opacity="0.9">z</text>
  <text x="14" y="-42" font-size="12" font-weight="800" fill="#ffffff" opacity="0.7">z</text>
</g>''')

# --- doctor's desk along the right wall ---
dx0, dy0 = 4.3, 0.3
floor_ellipse(5.8, 1.3, 0, 1.6, "#000", 'opacity="0.08"')
for lx, ly in ((dx0 + 0.1, dy0 + 1.6), (dx0 + 2.8, dy0 + 1.6), (dx0 + 2.8, dy0 + 0.1)):
    box(lx, ly, 0, 0.14, 0.14, 1.45, "#cfd6d4")
box(dx0, dy0, 1.45, 3.0, 1.8, 0.14, "#e3c08f", top="#efd3a8")     # wood desktop
box(dx0 + 0.15, dy0 + 0.1, 0.65, 1.0, 1.6, 0.8, WHITE)           # drawer unit
for z in (0.9, 1.2):
    out.append(f'<polyline points="{pts((dx0 + 1.16, dy0 + 0.6, z), (dx0 + 1.16, dy0 + 1.1, z))}" stroke="#9aa8a4" stroke-width="3" stroke-linecap="round"/>')
# laptop (open, screen facing the room)
lz = 1.59
box(dx0 + 1.4, dy0 + 0.45, lz, 1.0, 0.75, 0.05, "#c9ced6")
poly(pts((dx0 + 1.4, dy0 + 0.45, lz + 0.05), (dx0 + 2.4, dy0 + 0.45, lz + 0.05), (dx0 + 2.4, dy0 + 0.35, lz + 0.8), (dx0 + 1.4, dy0 + 0.35, lz + 0.8)), "#b7bec8", OUTLINE)
poly(pts((dx0 + 1.47, dy0 + 0.44, lz + 0.12), (dx0 + 2.33, dy0 + 0.44, lz + 0.12), (dx0 + 2.33, dy0 + 0.36, lz + 0.74), (dx0 + 1.47, dy0 + 0.36, lz + 0.74)), "#a8e6d4")
# a paw icon on the screen
px_, py_ = P(dx0 + 1.9, dy0 + 0.4, lz + 0.43)
out.append(f'<g transform="translate({px_:.0f},{py_:.0f}) skewY(26.6)" fill="#4a7f74"><ellipse cx="0" cy="3" rx="6" ry="5"/><circle cx="-6" cy="-4" r="2.4"/><circle cx="-2" cy="-7" r="2.4"/><circle cx="2.5" cy="-7" r="2.4"/><circle cx="6.5" cy="-4" r="2.4"/></g>')
# mug with steam
cylinder(dx0 + 0.45, dy0 + 1.35, lz, 0.17, 0.32, "#f08a96")
mx_, my_ = P(dx0 + 0.45, dy0 + 1.35, lz + 0.4)
out.append(f'<path d="M{mx_ - 3:.0f},{my_:.0f} q-6,-10 0,-18 q6,-8 0,-18" stroke="#fff" stroke-width="2.5" fill="none" opacity="0.7" stroke-linecap="round"/>')
# stethoscope lying on the desk
s1 = P(dx0 + 2.55, dy0 + 1.4, lz + 0.02)
out.append(f'<path d="M{s1[0] - 50:.0f},{s1[1] - 8:.0f} c10,22 40,26 52,6 c6,-10 -8,-22 -20,-12" stroke="#4b6fbf" stroke-width="4.5" fill="none" stroke-linecap="round"/>'
           f'<ellipse cx="{s1[0] - 50:.0f}" cy="{s1[1] - 8:.0f}" rx="9" ry="5" fill="#c9ced6" stroke="#8a93a0" stroke-width="2"/>')
# little succulent on the desk
cylinder(dx0 + 2.7, dy0 + 0.45, lz, 0.17, 0.22, WHITE)
pp = P(dx0 + 2.7, dy0 + 0.45, lz + 0.22)
out.append(f'<g transform="translate({pp[0]:.0f},{pp[1]:.0f})" fill="#5fae7d"><ellipse cx="-6" cy="-8" rx="5" ry="10" transform="rotate(-25 -6 -8)"/><ellipse cx="6" cy="-8" rx="5" ry="10" transform="rotate(25 6 -8)"/><ellipse cx="0" cy="-12" rx="5" ry="11"/></g>')

# --- exam bed under the window (rounded, modern, mint cushion) ---
ex, ey = 0.35, 4.4
floor_ellipse(1.3, 6.4, 0, 1.6, "#000", 'opacity="0.1"')
for lx, ly in ((ex + 0.2, ey + 3.4), (ex + 1.55, ey + 3.4), (ex + 1.55, ey + 0.2)):
    cylinder(lx, ly, 0, 0.09, 1.0, "#c3cbc9")
box(ex, ey, 1.0, 1.9, 3.8, 0.35, WHITE)
box(ex + 0.05, ey + 0.05, 1.35, 1.8, 3.7, 0.22, MINT, top="#a6dccf")
# paper roll strip down the middle, pillow
poly(pts((ex + 0.5, ey + 0.05, 1.575), (ex + 1.35, ey + 0.05, 1.575), (ex + 1.35, ey + 3.75, 1.575), (ex + 0.5, ey + 3.75, 1.575)), "#ffffff", 'opacity="0.75"')
box(ex + 0.25, ey + 0.2, 1.57, 1.4, 0.8, 0.25, "#ffffff")
# a folded red-and-white blanket at the foot (Christmas touch)
box(ex + 0.1, ey + 2.85, 1.57, 1.7, 0.7, 0.12, RED)
for k in range(3):
    yk = ey + 2.95 + k * 0.22
    out.append(f'<polyline points="{pts((ex + 1.8, yk, 1.6), (ex + 1.8, yk, 1.69))}" stroke="#fff" stroke-width="3"/>')

# --- round mint stool in front of the desk ---
st = (5.6, 3.2)
floor_ellipse(*st, 0, 0.55, "#000", 'opacity="0.1"')
cylinder(*st, 0, 0.07, 0.75, "#b3bcbb")
floor_ellipse(*st, 0.05, 0.36, "#b3bcbb")
cylinder(*st, 0.75, 0.48, 0.2, MINT, top="#a6dccf")

# --- medicine cabinet (white, glass doors, little bottles) ---
cx0, cy0 = 7.7, 0.15
floor_ellipse(8.7, 0.9, 0, 1.1, "#000", 'opacity="0.1"')
box(cx0, cy0, 0, 2.0, 1.1, 4.4, WHITE)
# glass doors on the +y face (left-front face of the cabinet)
for k in range(2):
    a, b = cx0 + 0.12 + k * 0.92, cx0 + 0.92 + k * 0.92
    poly(pts((a, cy0 + 1.11, 2.0), (b, cy0 + 1.11, 2.0), (b, cy0 + 1.11, 4.2), (a, cy0 + 1.11, 4.2)), "#d8eef0", 'stroke="#c3cfd0" stroke-width="2"')
    for z, cols in ((2.1, ("#f08a96", "#8fd0c0", "#f6c859")), (3.15, ("#9cc2ff", "#f2b8c3", "#8fd0c0"))):
        for i, c in enumerate(cols):
            xx = a + 0.12 + i * 0.25
            poly(pts((xx, cy0 + 1.1, z), (xx + 0.17, cy0 + 1.1, z), (xx + 0.17, cy0 + 1.1, z + 0.6), (xx, cy0 + 1.1, z + 0.6)), c)
            poly(pts((xx + 0.04, cy0 + 1.1, z + 0.6), (xx + 0.13, cy0 + 1.1, z + 0.6), (xx + 0.13, cy0 + 1.1, z + 0.72), (xx + 0.04, cy0 + 1.1, z + 0.72)), "#ffffff")
    out.append(f'<polyline points="{pts((a, cy0 + 1.12, 3.1), (b, cy0 + 1.12, 3.1))}" stroke="#c3cfd0" stroke-width="3"/>')
    poly(pts((a + 0.1, cy0 + 1.12, 3.9), (a + 0.3, cy0 + 1.12, 3.9), (a + 0.12, cy0 + 1.12, 2.5), (a, cy0 + 1.12, 2.7)), "#ffffff", 'opacity="0.4"')
# lower closed doors with round knobs
for k in range(2):
    a = cx0 + 0.12 + k * 0.92
    poly(pts((a, cy0 + 1.11, 0.2), (a + 0.8, cy0 + 1.11, 0.2), (a + 0.8, cy0 + 1.11, 1.8), (a, cy0 + 1.11, 1.8)), "#eef0ec", 'stroke="#d5dad6" stroke-width="2"')
    kx, ky = P(a + (0.65 if k == 0 else 0.15), cy0 + 1.12, 1.0)
    out.append(f'<circle cx="{kx:.0f}" cy="{ky:.0f}" r="4" fill="#9aa8a4"/>')
# red cross on the cabinet's right face
rc = P(cx0 + 2.01, cy0 + 0.55, 3.1)
out.append(f'<g transform="translate({rc[0]:.0f},{rc[1]:.0f}) skewY(-26.6)"><rect x="-6" y="-17" width="12" height="34" rx="2" fill="{RED}"/><rect x="-17" y="-6" width="34" height="12" rx="2" fill="{RED}"/></g>')
# small wreath sitting on top of the cabinet
wt = P(cx0 + 1.0, cy0 + 0.55, 4.4)
out.append(f'<ellipse cx="{wt[0]:.0f}" cy="{wt[1] - 3:.0f}" rx="26" ry="13" fill="none" stroke="{TREE}" stroke-width="9"/>'
           f'<circle cx="{wt[0] - 8:.0f}" cy="{wt[1] + 9:.0f}" r="4" fill="{RED}"/><circle cx="{wt[0] + 10:.0f}" cy="{wt[1] + 8:.0f}" r="4" fill="{RED}"/>')

# --- big monstera plant in the front-left corner ---
pc = (0.9, 9.1)
floor_ellipse(*pc, 0, 0.75, "#000", 'opacity="0.12"')
cylinder(*pc, 0, 0.55, 0.9, "#e8e2d6")
floor_ellipse(*pc, 0.9, 0.48, "#6b4f3a")
lx_, ly_ = P(*pc, 0.9)
leaves = [(-38, -70, -30), (30, -80, 25), (-5, -110, -5), (-55, -30, -60), (50, -40, 55), (12, -55, 10)]
for ox, oy, rot in leaves:
    out.append(f'<path d="M{lx_:.0f},{ly_:.0f} Q{lx_ + ox * 0.4:.0f},{ly_ + oy * 0.6:.0f} {lx_ + ox:.0f},{ly_ + oy:.0f}" stroke="#3c7a4f" stroke-width="3" fill="none"/>')
    out.append(f'<g transform="translate({lx_ + ox:.0f},{ly_ + oy:.0f}) rotate({rot})"><path d="M0,-28 C26,-24 30,10 0,24 C-30,10 -26,-24 0,-28Z" fill="#4f9a63" stroke="#3c7a4f" stroke-width="2"/>'
               f'<path d="M0,-24 L0,20 M0,-8 L-14,-14 M0,2 L14,-4 M0,10 L-12,6" stroke="#3c7a4f" stroke-width="2" opacity="0.7"/></g>')

# --- warm overall light + vignette ---
out.append(f'<rect width="{W}" height="{H}" fill="url(#warm)"/>')
# title plate
out.append(f'<text x="{W / 2}" y="{H - 30}" text-anchor="middle" font-size="22" font-weight="700" fill="#dfe6ff" opacity="0.8">Concept: Clinica lui Muffy · cabinetul de Crăciun</text>')
out.append("</svg>")

import sys
open(sys.argv[1], "w", encoding="utf-8").write("\n".join(out))
print("ok", len(out))
