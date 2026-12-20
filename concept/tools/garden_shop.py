"""Concept art for Grădina (garden) and Magazinul (shop). Generates 4 SVGs in concept/:

    gradina.svg          the greenhouse, 3x3 pots, garden full (9/9)
    gradina_floare.svg   close-up after tapping a pot: one flower, big, with its watering timer
    gradina_catalog.svg  the 25 flowers to choose from + "garden full: pick one to remove"
    magazin.svg          the Christmas-market stall in front of the clinic, Muffy as shopkeeper

Run from the repo root:  python concept/tools/garden_shop.py
then render each with:   node concept/tools/render.js concept/X.svg concept/X.png 2

The isometric camera is the same as the clinic and the lab (see concept/README.md),
so the garden can later become a game background that swaps in the same 1200 x 945 frame.
"""
import math, random, re, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from flowers import FLOWERS, BY_ID, plant, shade, f  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
U, ZU = 48, 54
OX, OY = 600, 560
FRAME = "0 140 1200 945"     # the game frame (same crop as assets/camera.svg)
FONT = "font-family=\"Nunito, 'Trebuchet MS', 'DejaVu Sans', sans-serif\""

out = []
JOC = False    # True: tools/gradina_assets.py asks for the game's version (no UI, no pots, no prices)

def P(x, y, z=0):
    return (OX + (x - y) * U, OY + (x + y) * U / 2 - z * ZU)

def pts(*p3):
    return " ".join(f"{a:.1f},{b:.1f}" for a, b in (P(*p) for p in p3))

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

def cylinder(cx, cy, z, r, h, c, top=None, taper=1.0):
    """Vertical cylinder (taper < 1 = narrower at the bottom, like a flower pot)."""
    x0, y0 = P(cx, cy, z)
    x1, y1 = P(cx, cy, z + h)
    rx, ry = r * U, r * U * 0.5
    bx, by = rx * taper, ry * taper
    gid = f"cyl{len(out)}"
    out.append(f'<defs><linearGradient id="{gid}" x1="0" x2="1"><stop offset="0" stop-color="{shade(c, 0.95)}"/>'
               f'<stop offset="0.5" stop-color="{shade(c, 0.82)}"/><stop offset="1" stop-color="{shade(c, 0.66)}"/></linearGradient></defs>')
    out.append(f'<path d="M{x0 - bx:.1f},{y0:.1f} A{bx:.1f},{by:.1f} 0 0 0 {x0 + bx:.1f},{y0:.1f} L{x1 + rx:.1f},{y1:.1f} '
               f'A{rx:.1f},{ry:.1f} 0 0 1 {x1 - rx:.1f},{y1:.1f} Z" fill="url(#{gid})" {OUTLINE}/>')
    out.append(f'<ellipse cx="{x1:.1f}" cy="{y1:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{top or c}" {OUTLINE}/>')

def lwall_rect(y0, y1, z0, z1, fill, x=0.02, extra=""):
    poly(pts((x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)), fill, extra)

def rwall_rect(x0, x1, z0, z1, fill, y=0.02, extra=""):
    poly(pts((x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)), fill, extra)

def on_rwall(x, y, z, inner):
    """Flat drawing glued to a wall that runs along x (moving +x goes (U, U/2) on screen)."""
    sx, sy = P(x, y, z)
    return f'<g transform="matrix(1 0.5 0 1 {sx:.1f} {sy:.1f})">{inner}</g>'

def on_lwall(x, y, z, inner):
    """Flat drawing glued to a wall that runs along y."""
    sx, sy = P(x, y, z)
    return f'<g transform="matrix(1 -0.5 0 1 {sx:.1f} {sy:.1f})">{inner}</g>'

LIGHTS = ["#ffd36e", "#ff8a8a", "#8ee6c8", "#9cc2ff", "#ffb4e1"]

def garland(p_at, n_loops, length, sag_k=0.35):
    pts_, k = [], 0
    steps = n_loops * 10
    for i in range(steps + 1):
        t = i / steps
        pts_.append((t * length, sag_k * math.sin(math.pi * ((t * n_loops) % 1))))
    line = " ".join(f"{a:.1f},{b:.1f}" for a, b in (P(*p_at(s, z)) for s, z in pts_))
    out.append(f'<polyline points="{line}" fill="none" stroke="#2f5d45" stroke-width="2.2"/>')
    for i, (s, sag) in enumerate(pts_):
        if i % 3 == 1:
            bx, by = P(*p_at(s, sag))
            c = LIGHTS[k % len(LIGHTS)]; k += 1
            out.append(f'<circle class="bec b{k % 3}" cx="{bx:.1f}" cy="{by + 4:.1f}" r="11" fill="{c}" opacity="0.35" filter="url(#blur2)"/>')
            out.append(f'<circle cx="{bx:.1f}" cy="{by + 4:.1f}" r="4.2" fill="{c}"/>')

# ---------------- icons used by the UI ----------------

def coin(x, y, r=13):
    return (f'<circle cx="{f(x)}" cy="{f(y)}" r="{r}" fill="#f6c859" stroke="#c99526" stroke-width="2"/>'
            f'<circle cx="{f(x)}" cy="{f(y)}" r="{r * 0.62:.1f}" fill="none" stroke="#e0a63a" stroke-width="1.6"/>'
            f'<path d="M{f(x - r * 0.25)},{f(y - r * 0.55)} l0,{r * 1.1:.1f}" stroke="#fff3c4" stroke-width="2" opacity="0.8"/>')

def heart(x, y, s=1.0, c="#e0485a"):
    return (f'<path transform="translate({f(x)},{f(y)}) scale({s})" d="M0,9 C-14,0 -12,-12 -5,-12 C-2,-12 0,-9 0,-7 C0,-9 2,-12 5,-12 C12,-12 14,0 0,9 Z" '
            f'fill="{c}" stroke="{shade(c, 0.7)}" stroke-width="1.5"/>'
            f'<circle transform="translate({f(x)},{f(y)}) scale({s})" cx="-5" cy="-7" r="2.2" fill="#fff" opacity="0.7"/>')

def drop(x, y, s=1.0, c="#5fb3e8"):
    return (f'<path transform="translate({f(x)},{f(y)}) scale({s})" d="M0,-14 C6,-5 10,0 10,5 C10,11 5,15 0,15 C-5,15 -10,11 -10,5 C-10,0 -6,-5 0,-14 Z" '
            f'fill="{c}" stroke="{shade(c, 0.7)}" stroke-width="1.6"/>'
            f'<ellipse transform="translate({f(x)},{f(y)}) scale({s})" cx="-4" cy="5" rx="2.4" ry="4" fill="#fff" opacity="0.7"/>')

def trowel(x, y, s=1.0):
    return (f'<g transform="translate({f(x)},{f(y)}) scale({s}) rotate(35)">'
            f'<rect x="-3.5" y="-22" width="7" height="14" rx="3" fill="#b8794e"/>'
            f'<path d="M0,-9 L0,-5" stroke="#8a93a0" stroke-width="3"/>'
            f'<path d="M-9,-5 L9,-5 C9,8 3,16 0,20 C-3,16 -9,8 -9,-5 Z" fill="#cfd6dd" stroke="#8a93a0" stroke-width="1.6"/></g>')

def chip(x, y, icon, text, w=112):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="44" rx="22" fill="#fffaf2" stroke="#e9d9bd" stroke-width="3"/>'
            f'{icon}<text x="{x + w - 18}" y="{y + 30}" text-anchor="end" font-size="22" font-weight="800" fill="#5b4a3a">{text}</text>')

def wallet(right, y):
    return (chip(right - 232, y, coin(right - 232 + 24, y + 22), "85") +
            chip(right - 112, y, heart(right - 112 + 24, y + 24, 1.05), "4"))

def round_button(cx, cy, label, icon, r=38):
    return (f'<circle cx="{cx}" cy="{cy + 4}" r="{r}" fill="#000" opacity="0.18"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#fffaf2" stroke="#8fc7b8" stroke-width="4"/>{icon}'
            f'<text x="{cx}" y="{cy + r + 24}" text-anchor="middle" font-size="17" font-weight="800" fill="#ffffff" '
            f'stroke="#2a2f5a" stroke-width="4" paint-order="stroke">{label}</text>')

def back_arrow(cx, cy):
    return f'<path d="M{cx + 12},{cy} L{cx - 12},{cy} M{cx - 2},{cy - 11} L{cx - 13},{cy} L{cx - 2},{cy + 11}" stroke="#4a7f74" stroke-width="6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'

def seed_packet(cx, cy):
    return (f'<rect x="{cx - 14}" y="{cy - 18}" width="28" height="36" rx="3" fill="#f6e3b8" stroke="#b8794e" stroke-width="2.5"/>'
            f'<path d="M{cx - 14},{cy - 12} l4,-4 4,4 4,-4 4,4 4,-4 4,4 4,-4" stroke="#b8794e" stroke-width="2" fill="none"/>'
            f'<g transform="translate({cx},{cy + 9}) scale(0.32)">{plant("lalea")}</g>')

# ---------------- Muffy, reused from the game's own sprite ----------------

HAT = """
  <path d="M290,348 C290,250 340,212 390,212 C440,212 490,250 490,348 Z" fill="#d9535f" stroke="#a83a45" stroke-width="5"/>
  <path d="M300,292 Q390,262 480,292" stroke="#fbf8f2" stroke-width="16" fill="none"/>
  <path d="M318,300 l10,-6 10,6 10,-6 10,6 10,-6 10,6 10,-6 10,6 10,-6 10,6 10,-6 10,6 10,-6 10,6 10,-6" stroke="#d9535f" stroke-width="4" fill="none" opacity="0.8"/>
  <rect x="278" y="318" width="224" height="48" rx="24" fill="#fbf8f2" stroke="#d8d2c8" stroke-width="4"/>
  <g stroke="#e4ded4" stroke-width="5" stroke-linecap="round">""" + "".join(
    f'<path d="M{x},328 L{x},356"/>' for x in range(298, 488, 15)) + """</g>
  <circle cx="390" cy="204" r="32" fill="#fbf8f2" stroke="#d8d2c8" stroke-width="4"/>
  <circle cx="378" cy="194" r="9" fill="#ffffff"/>
"""

SCARF = """
  <path d="M262,528 C320,590 460,590 518,528 L526,572 C460,636 320,636 254,572 Z" fill="#d9535f" stroke="#a83a45" stroke-width="4"/>
  <path d="M300,566 L296,606 M350,582 L348,622 M400,588 L400,626 M450,582 L452,620 M494,562 L498,598" stroke="#fbf8f2" stroke-width="10"/>
  <path d="M424,592 L404,728 L460,732 L468,596 Z" fill="#d9535f" stroke="#a83a45" stroke-width="4"/>
  <path d="M414,646 L464,650 M409,688 L462,692" stroke="#fbf8f2" stroke-width="10"/>
  <path d="M408,732 l-3,16 M420,733 l-2,16 M432,734 l0,16 M444,734 l1,16 M456,735 l3,16" stroke="#d9535f" stroke-width="5" stroke-linecap="round"/>
"""

CAN = """
  <path d="M652,780 C694,760 718,722 732,694" stroke="#5aa996" stroke-width="18" fill="none" stroke-linecap="round"/>
  <ellipse cx="738" cy="684" rx="22" ry="13" transform="rotate(-35 738 684)" fill="#a6dccf" stroke="#3f7f70" stroke-width="5"/>
  <path d="M520,700 L524,812 C526,840 654,840 656,812 L660,700 Z" fill="#8fd0c0" stroke="#3f7f70" stroke-width="5"/>
  <path d="M540,722 L542,806" stroke="#ffffff" stroke-width="11" opacity="0.45" stroke-linecap="round"/>
  <path transform="translate(600,766) scale(1.6)" d="M0,9 C-14,0 -12,-12 -5,-12 C-2,-12 0,-9 0,-7 C0,-9 2,-12 5,-12 C12,-12 14,0 0,9 Z" fill="#f2b8c3"/>
  <ellipse cx="590" cy="700" rx="70" ry="18" fill="#a6dccf" stroke="#3f7f70" stroke-width="5"/>
  <ellipse cx="590" cy="700" rx="50" ry="10" fill="#3f7f70" opacity="0.35"/>
  <path d="M538,702 C540,616 640,616 644,702" stroke="#3f7f70" stroke-width="13" fill="none" stroke-linecap="round"/>
  <!-- the paw that holds the handle -->
  <path d="M452,664 C500,640 548,630 586,630" fill="none" stroke="#5f5f6b" stroke-width="62" stroke-linecap="round"/>
  <path d="M452,664 C500,640 548,630 586,630" fill="none" stroke="#8f909b" stroke-width="54" stroke-linecap="round"/>
  <path d="M492,650 q10,12 24,4 M530,640 q10,12 24,4" stroke="#6b6c77" stroke-width="8" fill="none" stroke-linecap="round"/>
  <circle cx="594" cy="628" r="36" fill="url(#UIDwhite)" stroke="#5f5f6b" stroke-width="4"/>
  <path d="M574,618 q20,-8 40,0" stroke="#c9c8d0" stroke-width="4" fill="none" stroke-linecap="round"/>
"""

_n = [0]

def muffy(tx, ty, s, variant="wave", hat=False, scarf=False, mirror=False):
    """Muffy's game sprite (assets/muffy.svg) placed with her feet at (tx, ty).
    variant 'wave' keeps her waving paw, 'can' swaps it for a paw holding a watering can.
    Her stethoscope comes off outside the clinic."""
    _n[0] += 1
    uid = f"m{_n[0]}"
    src = (ROOT / "assets" / "muffy.svg").read_text(encoding="utf-8")
    body = src[src.index(">") + 1: src.rindex("</svg>")]
    body = body[:body.index("<!-- STETHOSCOPE")] + body[body.index("<!-- EARS"):]
    extra = ""
    if variant == "can":
        body = body[:body.index("<!-- RAISED PAW")]
        extra += CAN
    if scarf:
        # the scarf goes under the head: put it right before the ears/head
        i = body.index("<!-- EARS")
        body = body[:i] + SCARF + body[i:]
    if hat:
        extra += HAT
    body = (body + extra).replace("UID", "")
    body = re.sub(r'id="([\w-]+)"', lambda m: f'id="{uid}{m.group(1)}"', body)
    body = re.sub(r'url\(#([\w-]+)\)', lambda m: f'url(#{uid}{m.group(1)})', body)
    sx = -s if mirror else s
    return f'<g transform="translate({f(tx)},{f(ty)}) scale({sx},{s}) translate(-390,-878)">{body}</g>'

# ---------------- shared defs ----------------

DEFS = """<defs>
  <radialGradient id="bg" cx="50%" cy="45%" r="75%"><stop offset="0" stop-color="#3b4a86"/><stop offset="1" stop-color="#1c2246"/></radialGradient>
  <linearGradient id="night" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1f2b5c"/><stop offset="1" stop-color="#5a6aa8"/></linearGradient>
  <linearGradient id="frost" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#ffffff" stop-opacity="0.75"/><stop offset="0.35" stop-color="#eaf3ff" stop-opacity="0.25"/><stop offset="1" stop-color="#ffffff" stop-opacity="0.05"/></linearGradient>
  <radialGradient id="glow" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#ffe9a8" stop-opacity="0.6"/><stop offset="1" stop-color="#ffe9a8" stop-opacity="0"/></radialGradient>
  <radialGradient id="warm" cx="45%" cy="55%" r="65%"><stop offset="0" stop-color="#ffd98a" stop-opacity="0.16"/><stop offset="1" stop-color="#ffd98a" stop-opacity="0"/></radialGradient>
  <linearGradient id="window" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe7a6"/><stop offset="1" stop-color="#f7b867"/></linearGradient>
  <filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="6"/></filter>
  <filter id="blur2"><feGaussianBlur stdDeviation="2"/></filter>
</defs>"""

def start(viewbox="0 140 1200 945", w=1200, h=945):
    out.clear()
    out.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{viewbox}" width="{w}" height="{h}" {FONT}>')
    out.append(DEFS)

def save(name):
    out.append("</svg>")
    (ROOT / ("assets" if JOC else "concept") / name).write_text("\n".join(out), encoding="utf-8")
    print("wrote", name)

def snowfall(x0, y0, x1, y1, n, seed):
    rnd = random.Random(seed)
    for _ in range(n):
        x, y, r = rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd.uniform(1, 3.4)
        out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="#fff" opacity="{rnd.uniform(0.25, 0.8):.2f}"/>')

# =====================================================================
# 1. GRĂDINA: a winter greenhouse built against the clinic's outer wall
# =====================================================================

POT_COLORS = {"terra": "#d98c5f", "mint": "#8fd0c0", "pink": "#f2b8c3", "cream": "#efe6d6"}
C3 = (2.4, 4.6, 6.8)     # the 3x3 grid: pot centres along x and along y (2.2 units apart)

# (ix, iy): flower, growth stage, pot colour, state
GARDEN = {
    (0, 0): ("brad", "bloom", "terra", ""),
    (1, 0): ("trandafir", "bloom", "pink", "watered"),
    (2, 0): ("orhidee", "bloom", "cream", ""),
    (0, 1): ("lalea", "bloom", "terra", ""),
    (1, 1): ("crin", "bud", "mint", ""),
    (2, 1): ("hortensie", "bloom", "terra", ""),
    (0, 2): ("craciunita", "bloom", "cream", ""),
    (1, 2): ("bujor", "soil", "terra", "new"),
    (2, 2): ("lavanda", "sprout", "pink", "thirsty"),
}

def pot(cx, cy, color, dry=False):
    """A pot on its stone tile. Returns the screen point of the soil centre."""
    box(cx - 0.95, cy - 0.95, 0, 1.9, 1.9, 0.12, "#d6c8b2", top="#e4d8c4")
    floor_ellipse(cx + 0.1, cy + 0.1, 0.12, 0.7, "#000", 'opacity="0.13"')
    c = POT_COLORS[color]
    cylinder(cx, cy, 0.12, 0.56, 0.66, c, taper=0.78)
    cylinder(cx, cy, 0.78, 0.66, 0.16, shade(c, 1.08))
    soil = "#a58262" if dry else "#5e4433"
    floor_ellipse(cx, cy, 0.94, 0.55, soil)
    sx, sy = P(cx, cy, 0.94)
    if dry:   # cracks in dry soil
        out.append(f'<path d="M{sx - 16:.0f},{sy:.0f} l7,-3 5,4 6,-2 M{sx + 4:.0f},{sy + 6:.0f} l6,-3 6,2" stroke="#7d5f45" stroke-width="1.4" fill="none"/>')
    if color == "pink":
        out.append(heart(sx, sy + 30, 0.8, "#ffffff").replace('fill="#ffffff"', 'fill="#ffffff" opacity="0.8"', 1))
    if color == "mint":   # a little white paw print painted on the pot
        out.append(f'<g transform="translate({sx:.0f},{sy + 30:.0f}) scale(0.5)" fill="#ffffff" opacity="0.85"><ellipse cx="0" cy="6" rx="10" ry="8"/><circle cx="-11" cy="-6" r="4.5"/><circle cx="-4" cy="-12" r="4.5"/><circle cx="4" cy="-12" r="4.5"/><circle cx="11" cy="-6" r="4.5"/></g>')
    return sx, sy

def scene_garden():
    start()
    W, H = 1200, 1120
    if not JOC:
        out.append(f'<rect width="{W}" height="{H}" fill="url(#bg)"/>')
        snowfall(0, 0, W, H, 150, 11)
    fx, fy = P(5, 5, -0.6)
    out.append(f'<ellipse cx="{fx:.0f}" cy="{fy + 30:.0f}" rx="560" ry="150" fill="#0d1230" opacity="0.45" filter="url(#soft)"/>')

    # floor slab: warm stone tiles
    T = 0.55
    poly(pts((0, 10, -T), (10, 10, -T), (10, 10, 0), (0, 10, 0)), "#b9a58a")
    poly(pts((10, 0, -T), (10, 10, -T), (10, 10, 0), (10, 0, 0)), "#9a876d")
    # snow piled against the outside of the slab
    for (a, b) in (((0, 10.15), (10, 10.15)), ((10.15, 0), (10.15, 10))):
        p0, p1 = P(*a, 0), P(*b, 0)
        n = 9
        d = f"M{p0[0]:.0f},{p0[1] + 4:.0f} "
        for i in range(1, n + 1):
            t = i / n
            x, y = p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t
            d += f"Q{x - (p1[0] - p0[0]) / n / 2:.0f},{y - (p1[1] - p0[1]) / n / 2 - 16:.0f} {x:.0f},{y + 4:.0f} "
        out.append(f'<path d="{d} L{p1[0]:.0f},{p1[1] + 34:.0f} L{p0[0]:.0f},{p0[1] + 34:.0f} Z" fill="#eef3ff" opacity="0.92"/>')
    poly(pts((0, 0, 0), (10, 0, 0), (10, 10, 0), (0, 10, 0)), "#e9dfcf")
    for i in range(1, 10):
        out.append(f'<polyline points="{pts((0, i, 0), (10, i, 0))}" stroke="#d2c4ad" stroke-width="1.4" fill="none"/>')
        out.append(f'<polyline points="{pts((i, 0, 0), (i, 10, 0))}" stroke="#d2c4ad" stroke-width="1.4" fill="none"/>')
    # a winding path of darker stones from the door to the front
    for (x, y) in ((7.3, 0.6), (7.6, 1.6), (8.4, 2.4), (8.7, 3.6), (8.6, 4.8), (8.9, 6.0), (8.6, 7.2), (8.9, 8.4), (8.5, 9.5)):
        floor_ellipse(x, y, 0.005, 0.36, "#d6c8b0")

    # --- right back wall (y = 0): the clinic's outside wall, with the door back inside ---
    WH = 6.6
    box(0, -0.45, -T, 10, 0.45, WH + T, "#efe9df", outline=False, top="#fbf8f2")
    poly(pts((0, 0, 0), (10, 0, 0), (10, 0, WH), (0, 0, WH)), "#f3e7d6")
    # brick texture (soft)
    rnd = random.Random(3)
    for row in range(int(WH / 0.4)):
        z = row * 0.4 + 0.2
        for k in range(14):
            x = (k * 0.8 + (row % 2) * 0.4)
            if x > 9.6 or rnd.random() < 0.55:
                continue
            poly(pts((x, 0.01, z), (x + 0.7, 0.01, z), (x + 0.7, 0.01, z + 0.3), (x, 0.01, z + 0.3)), "#ead8c2", 'opacity="0.8"')
    rwall_rect(0, 10, 0, 0.3, "#d8c7ae")
    # the clinic window (warm light, a peek at the powder-blue clinic inside)
    rwall_rect(1.4, 4.4, 2.3, 5.0, "#ffffff")
    rwall_rect(1.6, 4.2, 2.5, 4.8, "#b9d3df")
    rwall_rect(1.6, 4.2, 2.5, 3.2, "url(#window)", extra='opacity="0.7"')
    out.append(f'<polyline points="{pts((2.9, 0.03, 2.5), (2.9, 0.03, 4.8))}" stroke="#ffffff" stroke-width="6"/>')
    box(1.3, 0, 2.15, 3.2, 0.45, 0.14, "#ffffff")
    # three seed pots on the window sill
    for i, (x, fid) in enumerate(((1.8, "ghiocel"), (2.9, "narcisa"), (3.95, "zambila"))):
        cylinder(x, 0.25, 2.29, 0.2, 0.26, "#d98c5f")
        sx, sy = P(x, 0.25, 2.55)
        out.append(f'<g transform="translate({sx:.0f},{sy:.0f}) scale(0.42)">{plant(fid)}</g>')
    out.append(f'<ellipse cx="{P(2.9, 0, 3.7)[0]:.0f}" cy="{P(2.9, 0, 3.7)[1]:.0f}" rx="120" ry="80" fill="url(#glow)"/>')
    # door frame + mint door with a round window, sign "Clinica" above it
    rwall_rect(6.2, 8.4, 0, 4.4, "#b9d3df")
    rwall_rect(6.4, 8.2, 0, 4.2, "#8fd0c0", y=0.04)
    rwall_rect(6.6, 8.0, 0.4, 2.0, "#7cc0b0", y=0.05)
    rwall_rect(6.6, 8.0, 2.3, 3.9, "#7cc0b0", y=0.05)
    rwall_rect(6.85, 7.75, 2.55, 3.65, "url(#window)", y=0.06)
    kx, ky = P(7.95, 0.07, 2.1)
    out.append(f'<circle cx="{kx:.0f}" cy="{ky:.0f}" r="5" fill="#f6c859" stroke="#c99526"/>')
    # wreath on the door
    wx, wy = P(7.3, 0.08, 3.1)
    out.append(f'<ellipse cx="{wx:.0f}" cy="{wy:.0f}" rx="26" ry="28" fill="none" stroke="#3f8a5c" stroke-width="10"/>'
               f'<circle cx="{wx - 10:.0f}" cy="{wy + 20:.0f}" r="4" fill="#d9535f"/><circle cx="{wx + 10:.0f}" cy="{wy + 22:.0f}" r="4" fill="#d9535f"/>'
               f'<path d="M{wx - 8:.0f},{wy - 26:.0f} l8,6 8,-6 -2,12 -12,0 Z" fill="#d9535f"/>')
    out.append(on_rwall(6.45, 0.05, 5.2,
        '<rect x="0" y="0" width="104" height="38" rx="12" fill="#f7f5f0" stroke="#8fc7b8" stroke-width="3"/>'
        '<path d="M14,28 C-2,16 6,4 14,11 C22,4 30,16 14,28Z" fill="#d9535f"/>'
        '<text x="62" y="26" text-anchor="middle" font-size="18" font-weight="800" fill="#4a7f74">Clinica</text>'))
    # wall lantern with a warm halo
    lx, ly = P(5.6, 0.05, 4.2)
    out.append(f'<circle cx="{lx:.0f}" cy="{ly:.0f}" r="60" fill="url(#glow)"/>'
               f'<rect x="{lx - 8:.0f}" y="{ly - 14:.0f}" width="16" height="24" rx="4" fill="#ffe7a6" stroke="#3d3550" stroke-width="2.5"/>'
               f'<path d="M{lx - 10:.0f},{ly - 14:.0f} l10,-8 10,8 Z" fill="#3d3550"/>')
    # watering cans and a sack of soil by the wall
    cylinder(9.1, 0.8, 0, 0.35, 0.6, "#efe6d6")
    sx, sy = P(9.1, 0.8, 0.6)
    out.append(f'<text x="{sx:.0f}" y="{sy + 26:.0f}" text-anchor="middle" font-size="10" font-weight="800" fill="#8a6a4a">pământ</text>')

    # --- left back wall (x = 0): frosted glass gable, the greenhouse side ---
    GZ = lambda y: 6.6 + 1.8 * (1 - abs(y - 5) / 5)      # gable: highest in the middle
    lwall_rect(0, 10, 0, 0.9, "#cbbba5", x=0.0)
    # outside, seen through the glass: night, snowy hills, pine trees, snowflakes
    glass = [(0.02, 0, 0.9)] + [(0.02, y / 2, GZ(y / 2)) for y in range(21)] + [(0.02, 10, 0.9)]
    poly(pts(*glass), "url(#night)")
    poly(pts((0.02, 0, 0.9), (0.02, 0, 1.9), (0.02, 1.6, 2.5), (0.02, 3.4, 1.8), (0.02, 5.2, 2.6), (0.02, 7.2, 1.9), (0.02, 8.8, 2.4), (0.02, 10, 2.0), (0.02, 10, 0.9)), "#e6eeff")
    for ty, tz, hh in ((1.3, 2.3, 1.6), (2.2, 2.1, 1.1), (5.6, 2.45, 1.8), (6.4, 2.2, 1.2), (9.0, 2.25, 1.4)):
        poly(pts((0.02, ty - 0.45, tz), (0.02, ty + 0.45, tz), (0.02, ty, tz + hh)), "#2f5d55")
        poly(pts((0.02, ty - 0.25, tz + hh * 0.45), (0.02, ty + 0.25, tz + hh * 0.45), (0.02, ty, tz + hh * 0.75)), "#eef3ff", 'opacity="0.8"')
    mx, my = P(0.02, 3.6, 6.4)
    out.append(f'<circle cx="{mx:.0f}" cy="{my:.0f}" r="16" fill="#fff6d8"/><circle cx="{mx:.0f}" cy="{my:.0f}" r="40" fill="#fff6d8" opacity="0.12"/>')
    rnd = random.Random(5)
    for _ in range(46):
        yy = rnd.uniform(0.2, 9.8); zz = rnd.uniform(2.4, GZ(yy) - 0.2)
        sx, sy = P(0.02, yy, zz)
        out.append(f'<circle cx="{sx:.0f}" cy="{sy:.0f}" r="{rnd.uniform(1.2, 2.6):.1f}" fill="#fff" opacity="0.85"/>')
    # frost: a white gradient rising from the bottom of the glass + icy dots in the corners
    poly(pts(*glass), "url(#frost)")
    for k in range(5):
        y0 = k * 2
        for _ in range(16):
            yy = y0 + rnd.choice((rnd.uniform(0.1, 0.5), rnd.uniform(1.5, 1.9)))
            zz = rnd.uniform(1.0, 1.9)
            sx, sy = P(0.03, yy, zz)
            out.append(f'<circle cx="{sx:.0f}" cy="{sy:.0f}" r="{rnd.uniform(1.5, 4):.1f}" fill="#ffffff" opacity="{rnd.uniform(0.3, 0.7):.2f}"/>')
    # white glazing bars
    for k in range(6):
        y = k * 2
        out.append(f'<polyline points="{pts((0.03, y, 0.9), (0.03, y, GZ(y)))}" stroke="#f7f5f0" stroke-width="7"/>')
    out.append(f'<polyline points="{pts((0.03, 0, 3.9), (0.03, 10, 3.9))}" stroke="#f7f5f0" stroke-width="5"/>')
    out.append(f'<polyline points="{pts(*[(0.03, y / 2, GZ(y / 2)) for y in range(21)])}" stroke="#f7f5f0" stroke-width="9" fill="none"/>')
    out.append(f'<polyline points="{pts((0.03, 0, 0.9), (0.03, 10, 0.9))}" stroke="#f7f5f0" stroke-width="7"/>')
    # glass glints
    for y in (0.6, 4.6, 8.6):
        poly(pts((0.04, y, 5.0), (0.04, y + 0.5, 5.3), (0.04, y + 0.2, 3.3), (0.04, y - 0.2, 3.1)), "#ffffff", 'opacity="0.16"')
    # the roof: a glass ridge beam from the gable peak, rafters over the back half only
    # (the front of the roof is "cut away" like a dollhouse, so we can see in)
    garland(lambda s, sag: (s, 0.06, WH - 0.3 - sag), 5, 10)
    garland(lambda s, sag: (0.05, s, 0.75 + GZ(s) - 1.15 - sag * 0.5), 6, 10, 0.3)

    # a warm pool of light on the floor
    out.append(f'<ellipse cx="{P(5, 5)[0]:.0f}" cy="{P(5, 5)[1]:.0f}" rx="330" ry="160" fill="#ffd98a" opacity="0.12" filter="url(#soft)"/>')

    if JOC:   # the game draws the pots, plants and Muffy itself; the room keeps only the stone tiles
        for ix in range(3):
            for iy in range(3):
                box(C3[ix] - 0.95, C3[iy] - 0.95, 0, 1.9, 1.9, 0.12, "#d6c8b2", top="#e4d8c4")
        save("gradina.svg")
        return

    # --- pots, back to front; Muffy walks in the aisle on the right ---
    items = []
    for (ix, iy), v in GARDEN.items():
        items.append((C3[ix] + C3[iy], "pot", (C3[ix], C3[iy]) + v))
    MUFFY_AT = (9.6, 7.2)
    items.append((sum(MUFFY_AT) + 0.1, "muffy", MUFFY_AT))
    items.sort(key=lambda t: t[0])
    marks = []
    for _, kind, data in items:
        if kind == "pot":
            cx, cy, fid, stage, color, state = data
            sx, sy = pot(cx, cy, color, dry=(state == "thirsty"))
            out.append(f'<g transform="translate({sx:.0f},{sy:.0f}) scale(1.3)">{plant(fid, stage, droop=(state == "thirsty"))}</g>')
            if state == "new":   # little wooden name stake: "just planted"
                out.append(f'<path d="M{sx + 16:.0f},{sy + 2:.0f} l0,-26" stroke="#b8794e" stroke-width="3"/>'
                           f'<rect x="{sx + 2:.0f}" y="{sy - 40:.0f}" width="30" height="16" rx="3" fill="#e3c08f" stroke="#b8794e" stroke-width="1.5"/>'
                           f'<text x="{sx + 17:.0f}" y="{sy - 28:.0f}" text-anchor="middle" font-size="9" font-weight="800" fill="#7a5236">nou</text>')
            top = {"bloom": 140, "bud": 112, "sprout": 56, "soil": 44}[stage]
            if state in ("thirsty", "watered"):
                marks.append((state, sx, sy - top))
        else:
            mx_, my_ = P(*data)
            out.append(f'<ellipse cx="{mx_:.0f}" cy="{my_:.0f}" rx="52" ry="14" fill="#000" opacity="0.14"/>')
            out.append(muffy(mx_, my_, 0.28, "can", mirror=True))

    # --- watering marks (they belong to the UI, so they're drawn on top of everything) ---
    for state, x, y in marks:
        if state == "thirsty":
            # pulsing drop: in the game the two rings grow and fade in a loop (CSS animation)
            out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="34" fill="none" stroke="#8fd3ff" stroke-width="3" opacity="0.35"/>'
                       f'<circle cx="{x:.0f}" cy="{y:.0f}" r="27" fill="none" stroke="#8fd3ff" stroke-width="4" opacity="0.6"/>'
                       f'<circle cx="{x:.0f}" cy="{y:.0f}" r="21" fill="#ffffff" stroke="#5fb3e8" stroke-width="3"/>'
                       f'<path d="M{x - 6:.0f},{y + 19:.0f} L{x:.0f},{y + 28:.0f} L{x + 6:.0f},{y + 19:.0f} Z" fill="#ffffff"/>'
                       + drop(x, y, 0.95))
        else:
            # draining ring: full right after watering, it empties until the next watering is due
            frac, r = 0.7, 20
            C = 2 * math.pi * r
            out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r + 7}" fill="#ffffff" stroke="#d6e9f5" stroke-width="2" opacity="0.95"/>'
                       f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="none" stroke="#e3eef6" stroke-width="7"/>'
                       f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="none" stroke="#5fb3e8" stroke-width="7" stroke-linecap="round" '
                       f'stroke-dasharray="{C * frac:.1f} {C:.1f}" transform="rotate(-90 {x:.0f} {y:.0f})"/>'
                       + drop(x, y - 1, 0.62)
                       + f'<rect x="{x - 26:.0f}" y="{y + 30:.0f}" width="52" height="20" rx="10" fill="#2d5f8a" opacity="0.9"/>'
                       f'<text x="{x:.0f}" y="{y + 45:.0f}" text-anchor="middle" font-size="13" font-weight="800" fill="#fff">4h 12m</text>')

    out.append(f'<rect width="{W}" height="{H}" fill="url(#warm)"/>')
    # --- UI: back to the clinic, title, wallet, catalogue button ---
    out.append(round_button(76, 214, "Clinica", back_arrow(76, 214)))
    out.append('<rect x="440" y="166" width="320" height="52" rx="26" fill="#fffaf2" stroke="#e9d9bd" stroke-width="3"/>'
               '<text x="600" y="200" text-anchor="middle" font-size="24" font-weight="900" fill="#4a7f74">Grădina</text>'
               '<rect x="664" y="178" width="76" height="28" rx="14" fill="#8fd0c0"/>'
               '<text x="702" y="198" text-anchor="middle" font-size="16" font-weight="800" fill="#ffffff">9 / 9</text>')
    out.append(wallet(1176, 170))
    out.append(round_button(1120, 980, "Flori", seed_packet(1120, 978)))
    save("gradina.svg")

# =====================================================================
# 2. CLOSE-UP: tapping a pot zooms the camera onto it
# =====================================================================

def thin(svg):
    """Drawn 4x bigger, outlines would be 4x thicker too: halve the thin ones (stems stay)."""
    return re.sub(r'stroke-width="([\d.]+)"', lambda m: f'stroke-width="{float(m.group(1)) * (0.45 if float(m.group(1)) < 2 else 1):.2f}"', svg)

def scene_closeup():
    # the game's version is wider, so it can fill any iPad screen ("slice")
    start("-200 0 1600 945" if JOC else "0 0 1200 945", 1600 if JOC else 1200)
    out.append('<defs><filter id="bokeh" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="14"/></filter>'
               '<linearGradient id="cbg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#26346b"/><stop offset="0.6" stop-color="#4b5d9c"/><stop offset="1" stop-color="#d9c3a5"/></linearGradient>'
               '<linearGradient id="bench" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d6a777"/><stop offset="1" stop-color="#b98757"/></linearGradient>'
               '<radialGradient id="vig" cx="40%" cy="50%" r="75%"><stop offset="0.55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#0d1230" stop-opacity="0.55"/></radialGradient>'
               '<linearGradient id="potg" x1="0" x2="1"><stop offset="0" stop-color="#f6c2cd"/><stop offset="0.55" stop-color="#eaa6b4"/><stop offset="1" stop-color="#d98a9b"/></linearGradient></defs>')
    out.append('<rect x="-200" width="1600" height="945" fill="url(#cbg)"/>')
    # the greenhouse behind, out of focus ("depth of field"): glass bars, lights, other pots
    out.append('<g filter="url(#bokeh)">')
    for x in (60, 300, 540, 780, 1020):
        out.append(f'<rect x="{x}" y="0" width="16" height="640" fill="#f7f5f0" opacity="0.5"/>')
    out.append('<rect x="0" y="330" width="1200" height="12" fill="#f7f5f0" opacity="0.4"/>')
    out.append('<path d="M0,560 Q200,500 420,540 T800,520 T1200,540 L1200,700 L0,700 Z" fill="#e6eeff" opacity="0.55"/>')
    for (x, y, c, r) in ((140, 600, "#d98c5f", 70), (980, 610, "#8fd0c0", 80), (1130, 580, "#d98c5f", 60), (300, 640, "#efe6d6", 60)):
        out.append(f'<rect x="{x - r}" y="{y}" width="{2 * r}" height="{r * 1.4}" rx="18" fill="{c}"/>')
    for (x, y, c, r) in ((140, 520, "#e0485a", 46), (980, 510, "#86a8ea", 56), (1130, 500, "#3f8a5c", 44), (300, 560, "#f6c445", 40)):
        out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>')
    out.append('</g>')
    rnd = random.Random(9)
    for _ in range(26):   # bokeh: out-of-focus fairy lights become soft discs
        x, y = rnd.uniform(0, 1200), rnd.uniform(20, 380)
        c = rnd.choice(LIGHTS)
        out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rnd.uniform(10, 26):.0f}" fill="{c}" opacity="{rnd.uniform(0.18, 0.4):.2f}"/>')
    # bench
    out.append('<path d="M-200,800 L1400,800 L1400,945 L-200,945 Z" fill="url(#bench)"/>')
    out.append('<path d="M-200,800 L1400,800" stroke="#e6bf92" stroke-width="6"/>')
    for y in (846, 896):
        out.append(f'<path d="M-200,{y} L1400,{y}" stroke="#a87a4c" stroke-width="2" opacity="0.6"/>')
    out.append('<ellipse cx="440" cy="842" rx="210" ry="26" fill="#000" opacity="0.22" filter="url(#soft)"/>')
    if JOC:
        save("gradina_aproape.svg")
        return

    # the pot, seen from the front (pink, with a white heart)
    cx = 440
    out.append(f'<path d="M{cx - 160},612 L{cx + 160},612 L{cx + 128},826 C{cx + 126},838 {cx - 126},838 {cx - 128},826 Z" fill="url(#potg)" stroke="#b96a7e" stroke-width="3"/>')
    out.append(f'<rect x="{cx - 182}" y="568" width="364" height="58" rx="16" fill="#f8cdd6" stroke="#b96a7e" stroke-width="3"/>')
    out.append(f'<path d="M{cx - 160},586 L{cx + 160},586" stroke="#ffffff" stroke-width="4" opacity="0.5"/>')
    out.append(f'<ellipse cx="{cx}" cy="570" rx="168" ry="20" fill="#5e4433"/>')
    out.append(f'<ellipse cx="{cx - 30}" cy="566" rx="120" ry="10" fill="#7a5a44" opacity="0.6"/>')
    out.append(heart(cx, 712, 3.2, "#ffffff").replace('fill="#ffffff"', 'fill="#ffffff" opacity="0.85"', 1))
    out.append(f'<path d="M{cx - 110},640 L{cx - 92},800" stroke="#ffffff" stroke-width="10" opacity="0.25" stroke-linecap="round"/>')
    # wet soil darkened around the stem + a couple of water drops on the leaves
    out.append(f'<ellipse cx="{cx + 10}" cy="572" rx="90" ry="11" fill="#3e2c21" opacity="0.6"/>')
    # the rose: a side bud behind, then the main plant
    out.append(f'<g transform="translate({cx + 60},572) rotate(16) scale(3.6)">{thin(plant("trandafir", "bud"))}</g>')
    out.append(f'<g transform="translate({cx - 70},572) rotate(-14) scale(3.2)">{thin(plant("trandafir", "bud"))}</g>')
    out.append(f'<g transform="translate({cx},572) scale(4.6)">{thin(plant("trandafir", "bloom"))}</g>')
    for (x, y) in ((cx - 150, 470), (cx + 140, 488), (cx - 40, 300)):
        out.append(drop(x, y, 0.55, "#bfe6ff"))
    # wooden name stake stuck in the soil
    out.append(f'<path d="M{cx + 120},582 L{cx + 124},470" stroke="#b8794e" stroke-width="7" stroke-linecap="round"/>'
               f'<rect x="{cx + 66}" y="430" width="118" height="44" rx="8" fill="#e3c08f" stroke="#b8794e" stroke-width="3" transform="rotate(-6 {cx + 124} 452)"/>'
               f'<text x="{cx + 125}" y="459" text-anchor="middle" font-size="19" font-weight="900" fill="#7a5236" transform="rotate(-6 {cx + 124} 452)">Trandafir</text>')

    # info card on the right
    X, Y, Wc, Hc = 770, 170, 390, 620
    out.append(f'<rect x="{X}" y="{Y + 6}" width="{Wc}" height="{Hc}" rx="30" fill="#000" opacity="0.2"/>'
               f'<rect x="{X}" y="{Y}" width="{Wc}" height="{Hc}" rx="30" fill="#fffaf2" stroke="#e9d9bd" stroke-width="3"/>')
    out.append(f'<text x="{X + 32}" y="{Y + 56}" font-size="34" font-weight="900" fill="#b8405e">Trandafir</text>'
               f'<text x="{X + 32}" y="{Y + 86}" font-size="17" font-weight="700" fill="#8a7a6a">„regina florilor”</text>')
    # growth: 10 leaves, one per day
    out.append(f'<text x="{X + 32}" y="{Y + 136}" font-size="18" font-weight="800" fill="#5b4a3a">Crește: ziua 7 din 10</text>')
    for i in range(10):
        lx = X + 44 + i * 33
        c = "#5a9a5b" if i < 7 else "#e3dccf"
        out.append(f'<path d="M{lx},{Y + 176} C{lx + 12},{Y + 168} {lx + 10},{Y + 154} {lx},{Y + 148} C{lx - 10},{Y + 154} {lx - 12},{Y + 168} {lx},{Y + 176} Z" fill="{c}"/>')
    out.append(f'<text x="{X + 32}" y="{Y + 210}" font-size="15" font-weight="700" fill="#8a7a6a">În 3 zile e înflorit de tot.</text>')
    # watering timer ring
    rx_, ry_, r = X + 108, Y + 318, 62
    C = 2 * math.pi * r
    out.append(f'<circle cx="{rx_}" cy="{ry_}" r="{r}" fill="none" stroke="#e3eef6" stroke-width="16"/>'
               f'<circle cx="{rx_}" cy="{ry_}" r="{r}" fill="none" stroke="#5fb3e8" stroke-width="16" stroke-linecap="round" stroke-dasharray="{C * 0.7:.1f} {C:.1f}" transform="rotate(-90 {rx_} {ry_})"/>'
               + drop(rx_, ry_ - 2, 1.5))
    out.append(f'<text x="{X + 196}" y="{Y + 300}" font-size="30" font-weight="900" fill="#2d5f8a">4h 12m</text>'
               f'<text x="{X + 196}" y="{Y + 326}" font-size="15" font-weight="700" fill="#5b4a3a">până trebuie</text>'
               f'<text x="{X + 196}" y="{Y + 346}" font-size="15" font-weight="700" fill="#5b4a3a">udată din nou</text>')
    # buttons
    by = Y + 420
    out.append(f'<rect x="{X + 32}" y="{by}" width="{Wc - 64}" height="64" rx="32" fill="#d7e7f1"/>'
               + drop(X + 92, by + 32, 1.0, "#9cc6e0") +
               f'<text x="{X + Wc / 2 + 20}" y="{by + 41}" text-anchor="middle" font-size="22" font-weight="900" fill="#7d9bb0">Udă (mai târziu)</text>')
    out.append(f'<rect x="{X + 32}" y="{by + 86}" width="{Wc - 64}" height="58" rx="29" fill="#fffaf2" stroke="#e0b9a8" stroke-width="3"/>'
               + trowel(X + 88, by + 114, 1.05) +
               f'<text x="{X + Wc / 2 + 20}" y="{by + 123}" text-anchor="middle" font-size="20" font-weight="800" fill="#a8584a">Scoate floarea</text>')
    out.append(f'<text x="{X + Wc / 2}" y="{by + 172}" text-anchor="middle" font-size="13.5" font-weight="700" fill="#8a7a6a">(face loc pentru alta, o păstrezi în Ierbar)</text>')

    out.append('<rect width="1200" height="945" fill="url(#vig)"/>')
    out.append(round_button(76, 76, "Grădina", back_arrow(76, 76)))
    out.append(wallet(1176, 34))
    save("gradina_floare.svg")

# =====================================================================
# 3. CATALOGUE: 25 flowers; the garden is full, so one has to make room
# =====================================================================

PLANTED = {"trandafir", "orhidee", "lalea", "crin", "hortensie", "craciunita", "bujor", "lavanda"}
WALLET_B, WALLET_H = 85, 4
PRICES = {"orhidee": ("b", 90), "hortensie": ("b", 70), "crin": ("b", 60), "camelie": ("b", 95), "gardenie": ("b", 100),
          "iris": ("b", 65), "liliac": ("b", 55), "lotus": ("h", 5), "magnolie": ("h", 4), "cires": ("h", 3)}

def price_of(fl):
    return PRICES.get(fl["id"], fl["price"])

def affordable(p):
    return p[1] <= (WALLET_B if p[0] == "b" else WALLET_H)

def price_tag(x, y, p, w=64):
    """Little wooden tag: coin or heart + number."""
    icon = coin(x - w / 2 + 14, y, 9) if p[0] == "b" else heart(x - w / 2 + 14, y + 1, 0.7)
    return (f'<rect x="{f(x - w / 2)}" y="{f(y - 12)}" width="{w}" height="24" rx="7" fill="#e3c08f" stroke="#b8794e" stroke-width="2"/>'
            f'<circle cx="{f(x - w / 2 + 5)}" cy="{f(y)}" r="2" fill="#b8794e"/>' + icon +
            f'<text x="{f(x + w / 2 - 8)}" y="{f(y + 6)}" text-anchor="end" font-size="15" font-weight="900" fill="#6b4529">{p[1]}</text>')

def scene_catalogue():
    start("0 0 1200 945")
    out.append('<defs><linearGradient id="dim" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1c2246"/><stop offset="1" stop-color="#2f3b72"/></linearGradient></defs>')
    out.append('<rect width="1200" height="945" fill="url(#dim)"/>')
    snowfall(0, 0, 1200, 945, 90, 21)
    out.append(round_button(70, 66, "Grădina", back_arrow(70, 66), r=34))
    out.append(wallet(1176, 26))
    # the catalogue sheet
    X, Y, Wp, Hp = 130, 24, 660, 900
    out.append(f'<rect x="{X}" y="{Y + 8}" width="{Wp}" height="{Hp}" rx="30" fill="#000" opacity="0.25"/>'
               f'<rect x="{X}" y="{Y}" width="{Wp}" height="{Hp}" rx="30" fill="#fbf3e4" stroke="#e9d9bd" stroke-width="3"/>')
    out.append(f'<text x="{X + 30}" y="{Y + 50}" font-size="30" font-weight="900" fill="#4a7f74">Flori de plantat</text>'
               f'<text x="{X + Wp - 30}" y="{Y + 50}" text-anchor="end" font-size="16" font-weight="800" fill="#8a7a6a">25 de flori · 8 în grădină</text>')
    cw, ch, gx, gy = 120, 150, X + 22, Y + 74
    for i, fl in enumerate(FLOWERS):
        c, r = i % 5, i // 5
        x, y = gx + c * (cw + 4), gy + r * (ch + 6)
        p = price_of(fl)
        sel = fl["id"] == "soarelui"
        planted = fl["id"] in PLANTED
        pale = not affordable(p) and not planted
        op = ' opacity="0.42"' if pale else ""
        fill = "#fffaf2" if not planted else "#eef6ee"
        out.append(f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="16" fill="{fill}" stroke="{"#f2b632" if sel else "#eadcc4"}" stroke-width="{6 if sel else 2}"/>')
        if fl["price"][0] == "h" or p[0] == "h":
            out.append(f'<rect x="{x + 2}" y="{y + 2}" width="{cw - 4}" height="{ch - 4}" rx="14" fill="none" stroke="#f2b8c3" stroke-width="3" stroke-dasharray="6 5"/>')
        out.append(f'<g{op}><g transform="translate({x + cw / 2},{y + 98}) scale(0.8)">{plant(fl["id"])}</g></g>')
        name = fl["name"]
        fs = 14 if len(name) <= 12 else 12
        out.append(f'<text x="{x + cw / 2}" y="{y + 118}" text-anchor="middle" font-size="{fs}" font-weight="800" fill="#5b4a3a"{op}>{name}</text>')
        if planted:
            out.append(f'<rect x="{x + 14}" y="{y + 126}" width="{cw - 28}" height="18" rx="9" fill="#8fc7b8"/>'
                       f'<text x="{x + cw / 2}" y="{y + 139}" text-anchor="middle" font-size="11" font-weight="800" fill="#fff">în grădină</text>')
        else:
            out.append(f'<g{op}>{price_tag(x + cw / 2, y + 135, p)}</g>')
        if sel:
            out.append(f'<circle cx="{x + cw - 8}" cy="{y + 8}" r="14" fill="#f2b632" stroke="#fff" stroke-width="3"/>'
                       f'<path d="M{x + cw - 15},{y + 8} l5,5 9,-10" stroke="#fff" stroke-width="3.5" fill="none" stroke-linecap="round"/>')
    out.append(f'<text x="{X + Wp / 2}" y="{Y + Hp - 12}" text-anchor="middle" font-size="13" font-weight="700" fill="#8a7a6a">Florile pale costă mai mult decât ai acum · chenarul roz = se plătesc cu inimioare</text>')

    # the "garden is full" dialog: pick which flower leaves
    DX, DY, DW, DH = 818, 150, 362, 640
    out.append(f'<rect x="{DX}" y="{DY + 8}" width="{DW}" height="{DH}" rx="28" fill="#000" opacity="0.25"/>'
               f'<rect x="{DX}" y="{DY}" width="{DW}" height="{DH}" rx="28" fill="#fffaf2" stroke="#f2b632" stroke-width="4"/>')
    out.append(f'<text x="{DX + DW / 2}" y="{DY + 46}" text-anchor="middle" font-size="24" font-weight="900" fill="#b8405e">Grădina e plină!</text>'
               f'<text x="{DX + DW / 2}" y="{DY + 76}" text-anchor="middle" font-size="15.5" font-weight="700" fill="#5b4a3a">Alege ce floare scoți ca să faci</text>'
               f'<text x="{DX + DW / 2}" y="{DY + 97}" text-anchor="middle" font-size="15.5" font-weight="700" fill="#5b4a3a">loc pentru Floarea-soarelui.</text>')
    # mini 3x3 of the current garden (same layout as the greenhouse)
    order = [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1), (0, 2), (1, 2), (2, 2)]
    for k, (ix, iy) in enumerate(order):
        fid, stage, color, state = GARDEN[(ix, iy)]
        x, y = DX + 34 + ix * 100, DY + 122 + iy * 104
        chosen = fid == "lalea"
        out.append(f'<rect x="{x}" y="{y}" width="92" height="96" rx="14" fill="{"#fde3e3" if chosen else "#f4ecdf"}" stroke="{"#d9535f" if chosen else "#e3d6c0"}" stroke-width="{4 if chosen else 2}" {"stroke-dasharray=\'8 5\'" if chosen else ""}/>')
        out.append(f'<path d="M{x + 30},{y + 72} L{x + 62},{y + 72} L{x + 58},{y + 90} L{x + 34},{y + 90} Z" fill="{POT_COLORS[color]}" stroke="{shade(POT_COLORS[color], 0.75)}" stroke-width="1.5"/>')
        out.append(f'<g transform="translate({x + 46},{y + 72}) scale(0.55)">{plant(fid, stage)}</g>')
        if chosen:
            out.append(f'<circle cx="{x + 82}" cy="{y + 10}" r="17" fill="#ffffff" stroke="#d9535f" stroke-width="3"/>' + trowel(x + 82, y + 10, 0.6))
    out.append(f'<text x="{DX + DW / 2}" y="{DY + 458}" text-anchor="middle" font-size="16" font-weight="800" fill="#5b4a3a">Scoți: Lalea  →  Plantezi: Floarea-soarelui</text>')
    out.append(f'<rect x="{DX + 26}" y="{DY + 474}" width="{DW - 52}" height="50" rx="14" fill="#eef6ee"/>'
               f'<text x="{DX + DW / 2}" y="{DY + 495}" text-anchor="middle" font-size="13.5" font-weight="700" fill="#4a7f74">Laleaua nu se pierde: o presezi în Ierbar</text>'
               f'<text x="{DX + DW / 2}" y="{DY + 514}" text-anchor="middle" font-size="13.5" font-weight="700" fill="#4a7f74">și o poți replanta oricând, gratis.</text>')
    out.append(f'<rect x="{DX + 26}" y="{DY + 544}" width="170" height="60" rx="30" fill="#8fd0c0"/>'
               f'<text x="{DX + 111}" y="{DY + 581}" text-anchor="middle" font-size="21" font-weight="900" fill="#ffffff">Schimbă</text>'
               f'<rect x="{DX + 210}" y="{DY + 544}" width="126" height="60" rx="30" fill="#fffaf2" stroke="#e3d6c0" stroke-width="3"/>'
               f'<text x="{DX + 273}" y="{DY + 581}" text-anchor="middle" font-size="19" font-weight="800" fill="#8a7a6a">Renunț</text>')
    save("gradina_catalog.svg")

# =====================================================================
# 4. MAGAZINUL: a Christmas-market stall in front of the clinic
# =====================================================================

def item_pic(kind, x, y, s=1.0):
    """Small upright pictures for the shelves, (x, y) = where the item stands."""
    g = f'<g transform="translate({f(x)},{f(y)}) scale({s})">'
    if kind.startswith("flower:"):
        fid = kind.split(":")[1]
        g += (f'<path d="M-11,-16 L11,-16 L9,0 L-9,0 Z" fill="#d98c5f" stroke="#a8673f" stroke-width="1.5"/>'
              f'<rect x="-13" y="-19" width="26" height="5" rx="2" fill="#e39a6c"/>'
              f'<g transform="translate(0,-17) scale(0.42)">{plant(fid)}</g>')
    elif kind == "lampa":
        g += ('<rect x="-2" y="-30" width="4" height="28" fill="#8a93a0"/><ellipse cx="0" cy="-1" rx="10" ry="3" fill="#8a93a0"/>'
              '<path d="M-14,-30 L14,-30 L9,-46 L-9,-46 Z" fill="#ffe7a6" stroke="#d9b35a" stroke-width="1.5"/>'
              '<circle cx="0" cy="-34" r="16" fill="url(#glow)"/>')
    elif kind == "covor":
        g += ('<ellipse cx="0" cy="-8" rx="24" ry="9" fill="#f6dfe4" stroke="#e7b9c4" stroke-width="2"/>'
              '<ellipse cx="0" cy="-8" rx="15" ry="5" fill="none" stroke="#e7b9c4" stroke-width="1.5" stroke-dasharray="3 3"/>')
    elif kind == "tablou":
        g += ('<rect x="-17" y="-40" width="34" height="38" rx="2" fill="#e3c08f" stroke="#b8794e" stroke-width="2"/>'
              '<rect x="-12" y="-35" width="24" height="28" fill="#b9d3df"/>'
              '<path d="M-12,-14 L-4,-24 L2,-17 L6,-21 L12,-14 L12,-7 L-12,-7 Z" fill="#5a9a5b"/><circle cx="6" cy="-29" r="3" fill="#f6c859"/>')
    elif kind == "fotoliu":
        g += ('<rect x="-18" y="-34" width="36" height="22" rx="8" fill="#8fd0c0" stroke="#3f7f70" stroke-width="1.5"/>'
              '<rect x="-22" y="-20" width="44" height="14" rx="6" fill="#a6dccf" stroke="#3f7f70" stroke-width="1.5"/>'
              '<rect x="-20" y="-7" width="4" height="7" fill="#7a5236"/><rect x="16" y="-7" width="4" height="7" fill="#7a5236"/>')
    elif kind == "fundita":
        g += ('<path d="M0,-14 C-10,-26 -22,-22 -18,-12 C-22,-4 -10,0 0,-14 Z" fill="#ef7f9b" stroke="#c45a78" stroke-width="1.5"/>'
              '<path d="M0,-14 C10,-26 22,-22 18,-12 C22,-4 10,0 0,-14 Z" fill="#ef7f9b" stroke="#c45a78" stroke-width="1.5"/>'
              '<circle cx="0" cy="-14" r="5" fill="#f59ab5" stroke="#c45a78" stroke-width="1.5"/>')
    elif kind == "perna":
        g += ('<rect x="-20" y="-22" width="40" height="22" rx="10" fill="#f2b8c3" stroke="#c45a78" stroke-width="1.5"/>'
              '<g transform="translate(0,-11) scale(0.32)" fill="#ffffff"><ellipse cx="0" cy="6" rx="10" ry="8"/><circle cx="-11" cy="-6" r="4.5"/><circle cx="-4" cy="-12" r="4.5"/><circle cx="4" cy="-12" r="4.5"/><circle cx="11" cy="-6" r="4.5"/></g>')
    elif kind == "jucarie":   # a yarn ball
        g += ('<circle cx="0" cy="-13" r="13" fill="#9cc2ff" stroke="#5b7fc7" stroke-width="1.5"/>'
              '<path d="M-10,-20 Q0,-10 10,-22 M-12,-12 Q0,-2 12,-14 M-6,-3 Q2,-10 8,-2" stroke="#5b7fc7" stroke-width="1.5" fill="none"/>'
              '<path d="M10,-6 q8,4 12,6" stroke="#5b7fc7" stroke-width="1.5" fill="none"/>')
    elif kind == "pelerina":
        g += ('<path d="M-6,-34 L6,-34 L20,-2 L-20,-2 Z" fill="#7d5cc8" stroke="#5b3f9a" stroke-width="1.5"/>'
              '<circle cx="0" cy="-32" r="4" fill="#f6c859"/><path d="M-12,-8 l3,-4 3,4 3,-4 3,4 3,-4 3,4" stroke="#f6c859" stroke-width="1.5" fill="none"/>')
    elif kind == "scrisoare":
        g += ('<rect x="-20" y="-26" width="40" height="26" rx="3" fill="#fffaf2" stroke="#b8794e" stroke-width="1.5"/>'
              '<path d="M-20,-26 L0,-11 L20,-26" stroke="#b8794e" stroke-width="1.5" fill="none"/>' + heart(0, -12, 0.55, "#d9535f"))
    elif kind == "glob":
        g += ('<rect x="-12" y="-8" width="24" height="8" rx="2" fill="#b8794e"/>'
              '<circle cx="0" cy="-20" r="14" fill="#dff0ff" stroke="#9cc2ff" stroke-width="1.5" opacity="0.95"/>'
              '<path d="M-8,-12 L0,-28 L8,-12 Z" fill="#3f8a5c"/><circle cx="-6" cy="-24" r="1.2" fill="#fff"/><circle cx="5" cy="-28" r="1.2" fill="#fff"/><circle cx="7" cy="-18" r="1.2" fill="#fff"/>'
              '<circle cx="-5" cy="-27" r="3" fill="#ffffff" opacity="0.6"/>')
    elif kind == "coronita":
        g += ('<path d="M-16,-4 L-18,-24 L-8,-14 L0,-28 L8,-14 L18,-24 L16,-4 Z" fill="#f6c859" stroke="#c99526" stroke-width="1.5"/>'
              '<circle cx="0" cy="-12" r="3" fill="#e0485a"/><circle cx="-10" cy="-9" r="2.2" fill="#7ec8f0"/><circle cx="10" cy="-9" r="2.2" fill="#7ec8f0"/>')
    return g + "</g>"

def scene_shop():
    start()
    W, H = 1200, 1120
    if not JOC:
        out.append(f'<rect width="{W}" height="{H}" fill="url(#bg)"/>')
    snowfall(0, 0, W, H, 170, 31)
    fx, fy = P(5, 5, -0.6)
    out.append(f'<ellipse cx="{fx:.0f}" cy="{fy + 30:.0f}" rx="560" ry="150" fill="#0d1230" opacity="0.45" filter="url(#soft)"/>')
    # snowy ground slab
    T = 0.55
    poly(pts((0, 10, -T), (10, 10, -T), (10, 10, 0), (0, 10, 0)), "#c9d3ea")
    poly(pts((10, 0, -T), (10, 10, -T), (10, 10, 0), (10, 0, 0)), "#a9b5d3")
    poly(pts((0, 0, 0), (10, 0, 0), (10, 10, 0), (0, 10, 0)), "#f4f7fd")
    # trodden path (cobbles peeking out) from the clinic door to the stall and out
    for (x, y, r) in ((8.9, 0.9, 0.55), (8.7, 2.0, 0.6), (8.9, 3.2, 0.6), (8.4, 4.6, 0.7), (7.4, 6.0, 0.8), (6.0, 7.0, 0.85), (4.6, 7.8, 0.8), (3.2, 8.8, 0.75), (2.0, 9.6, 0.6)):
        floor_ellipse(x, y, 0.004, r, "#e6e9f1")
    rnd = random.Random(4)
    for _ in range(40):   # soft snow lumps
        floor_ellipse(rnd.uniform(0.5, 9.5), rnd.uniform(0.5, 9.5), 0.002, rnd.uniform(0.15, 0.4), "#ffffff", 'opacity="0.9"')

    # --- the clinic's facade along the back right (y = 0) ---
    FH = 7.4
    box(0, -0.6, -T, 10, 0.6, FH + T, "#f1e6d6", outline=False, top="#ffffff")
    poly(pts((0, 0, 0), (10, 0, 0), (10, 0, FH), (0, 0, FH)), "#f3e7d6")
    rwall_rect(0, 10, 0, 0.5, "#d8c7ae")
    rwall_rect(0, 10, FH - 0.4, FH, "#b9d3df")
    # snow on the roof edge, with icicles
    p0, p1 = P(0, 0.02, FH), P(10, 0.02, FH)
    out.append(f'<path d="M{p0[0]:.0f},{p0[1] - 6:.0f} L{p1[0]:.0f},{p1[1] - 6:.0f} L{p1[0]:.0f},{p1[1] + 8:.0f} ' +
               " ".join(f"Q{p0[0] + (p1[0] - p0[0]) * (1 - (i + 0.5) / 12):.0f},{p0[1] + (p1[1] - p0[1]) * (1 - (i + 0.5) / 12) + 20:.0f} {p0[0] + (p1[0] - p0[0]) * (1 - (i + 1) / 12):.0f},{p0[1] + (p1[1] - p0[1]) * (1 - (i + 1) / 12) + 8:.0f}" for i in range(12)) +
               ' Z" fill="#ffffff"/>')
    for i in range(1, 20):
        x, y = P(i * 0.5, 0.03, FH - 0.2)
        out.append(f'<path d="M{x - 3:.0f},{y + 10:.0f} L{x:.0f},{y + 10 + 8 + (i * 7) % 14:.0f} L{x + 3:.0f},{y + 10:.0f} Z" fill="#dff0ff"/>')
    # upper windows, warm light
    for x0 in (0.7, 3.4, 6.1):
        rwall_rect(x0 - 0.15, x0 + 2.05, 4.05, 6.55, "#ffffff")
        rwall_rect(x0, x0 + 1.9, 4.2, 6.4, "url(#window)")
        out.append(f'<polyline points="{pts((x0 + 0.95, 0.03, 4.2), (x0 + 0.95, 0.03, 6.4))}" stroke="#ffffff" stroke-width="5"/>')
        cx_, cy_ = P(x0 + 0.95, 0.03, 5.3)
        out.append(f'<ellipse cx="{cx_:.0f}" cy="{cy_:.0f}" rx="90" ry="70" fill="url(#glow)"/>')
        box(x0 - 0.2, 0, 3.9, 2.3, 0.3, 0.12, "#ffffff")
    # door, at the right end, with a sign and a wreath
    rwall_rect(8.2, 9.8, 0, 3.6, "#b9d3df")
    rwall_rect(8.35, 9.65, 0, 3.45, "#8fd0c0", y=0.04)
    rwall_rect(8.6, 9.4, 1.9, 3.1, "url(#window)", y=0.05)
    wx, wy = P(9.0, 0.06, 2.5)
    out.append(f'<ellipse cx="{wx:.0f}" cy="{wy:.0f}" rx="20" ry="22" fill="none" stroke="#3f8a5c" stroke-width="8"/><circle cx="{wx:.0f}" cy="{wy + 20:.0f}" r="4" fill="#d9535f"/>')
    out.append(on_rwall(7.95, 0.05, 4.95,
        '<rect x="0" y="0" width="120" height="42" rx="13" fill="#f7f5f0" stroke="#8fc7b8" stroke-width="3"/>'
        '<path d="M15,30 C-1,18 7,5 15,12 C23,5 31,18 15,30Z" fill="#d9535f"/>'
        '<text x="72" y="29" text-anchor="middle" font-size="21" font-weight="800" fill="#4a7f74">Clinica</text>'))
    garland(lambda s, sag: (s, 0.06, FH - 0.55 - sag), 6, 10)

    # --- the greenhouse peeking in on the back left (x = 0), glowing ---
    GZ = lambda y: 5.0 + 1.2 * (1 - abs(y - 5) / 5)
    lwall_rect(0, 10, 0, 0.7, "#cbbba5", x=0.0)
    gl = [(0.02, 0, 0.7)] + [(0.02, y / 2, GZ(y / 2)) for y in range(21)] + [(0.02, 10, 0.7)]
    poly(pts(*gl), "#ffe4a8", 'opacity="0.85"')
    for (yy, zz, c, r) in ((1.4, 1.5, "#e0485a", 14), (2.6, 1.6, "#f59ab5", 16), (4.2, 1.5, "#86a8ea", 18), (5.6, 1.6, "#f6c445", 15), (7.0, 1.5, "#9b82d6", 14), (8.4, 1.6, "#3f8a5c", 16)):
        sx, sy = P(0.02, yy, zz)
        out.append(f'<rect x="{sx - 12:.0f}" y="{sy:.0f}" width="24" height="22" rx="4" fill="#d98c5f" opacity="0.8"/><circle cx="{sx:.0f}" cy="{sy - 10:.0f}" r="{r}" fill="{c}" opacity="0.75"/>')
    poly(pts(*gl), "url(#frost)")
    for k in range(6):
        y = k * 2
        out.append(f'<polyline points="{pts((0.03, y, 0.7), (0.03, y, GZ(y)))}" stroke="#f7f5f0" stroke-width="6"/>')
    out.append(f'<polyline points="{pts(*[(0.03, y / 2, GZ(y / 2)) for y in range(21)])}" stroke="#ffffff" stroke-width="12" fill="none"/>')
    out.append(f'<polyline points="{pts((0.03, 0, 3.2), (0.03, 10, 3.2))}" stroke="#f7f5f0" stroke-width="4"/>')
    out.append(on_lwall(0.05, 3.6, 4.45,
        '<rect x="0" y="0" width="110" height="36" rx="12" fill="#f7f5f0" stroke="#8fc7b8" stroke-width="3"/>'
        '<text x="55" y="25" text-anchor="middle" font-size="18" font-weight="800" fill="#4a7f74">Grădina</text>'))
    # pine trees and a snowman on the left
    def pine(x, y, h):
        bx, by = P(x, y, 0)
        floor_ellipse(x, y, 0, 0.6, "#000", 'opacity="0.1"')
        for i, (dy, hw, hh) in enumerate(((0, 40 * h, 60 * h), (-38 * h, 32 * h, 52 * h), (-72 * h, 24 * h, 44 * h))):
            y0 = by + dy - 8
            out.append(f'<path d="M{bx - hw:.0f},{y0:.0f} Q{bx:.0f},{y0 + 10:.0f} {bx + hw:.0f},{y0:.0f} L{bx:.0f},{y0 - hh:.0f} Z" fill="{shade("#3f8a5c", 0.9 + i * 0.08)}" stroke="#2a6043" stroke-width="2"/>')
            out.append(f'<path d="M{bx - hw * 0.5:.0f},{y0 - hh * 0.5:.0f} Q{bx:.0f},{y0 - hh * 0.38:.0f} {bx + hw * 0.5:.0f},{y0 - hh * 0.5:.0f} L{bx:.0f},{y0 - hh:.0f} Z" fill="#ffffff" opacity="0.9"/>')
        out.append(f'<rect x="{bx - 5:.0f}" y="{by - 8:.0f}" width="10" height="12" fill="#7a5236"/>')
    pine(1.0, 5.6, 1.15)
    pine(1.6, 8.0, 0.9)

    # --- the stall: Muffy's counter on the left, open shelves on the right ---
    # In an isometric view no wall faces the camera head-on, so the shelves run along x
    # and slope down to the right. Keeping the counter only in front of Muffy leaves the
    # shelves uncovered; a long awning would also hide them, so the canopy is short.
    SX0, SX1, SY = 0.9, 9.3, 1.25     # back panel spans x, sits at y = SY
    RZ_BACK, RZ_FRONT, RY = 6.75, 6.2, 2.9
    PZ = 6.35                          # panel height
    floor_ellipse(5.0, 2.8, 0, 3.4, "#1c2246", 'opacity="0.05"')
    box(SX0, SY, 0, SX1 - SX0, 0.22, PZ, "#a0704a", top="#b98757")
    for k in range(1, 16):
        x = SX0 + k * (SX1 - SX0) / 16
        out.append(f'<polyline points="{pts((x, SY + 0.23, 0.2), (x, SY + 0.23, PZ))}" stroke="#8a5e3c" stroke-width="2" opacity="0.55"/>')
    # sign "Magazinul" above Muffy
    out.append(on_rwall(SX0 + 0.35, SY + 0.24, PZ - 0.35,
        '<rect x="0" y="0" width="150" height="44" rx="10" fill="#fbf3e4" stroke="#d9535f" stroke-width="4"/>'
        '<text x="75" y="30" text-anchor="middle" font-size="23" font-weight="900" fill="#b8405e">Magazinul</text>'))
    SH0, SH1, SD = 3.75, 9.15, 0.7
    levels = [("Flori", 0.75), ("Camera", 1.95), ("Muffy", 3.15)]
    shelf_items = {
        "Flori": [("flower:lalea", ("b", 15)), ("flower:narcisa", ("b", 15)), ("flower:gerbera", ("b", 30)), ("flower:camelie", ("b", 95))],
        "Camera": [("lampa", ("b", 40)), ("covor", ("b", 60)), ("tablou", ("b", 95)), ("fotoliu", ("b", 140))],
        "Muffy": [("fundita", ("b", 20)), ("perna", ("b", 35)), ("jucarie", ("b", 25)), ("pelerina", ("b", 110))],
    }
    case_items = [("scrisoare", ("h", 3)), ("glob", ("h", 4)), ("coronita", ("h", 6))]
    def shelf(z, label, fill="#e3c08f", stroke="#b8794e", inner=None):
        box(SH0, SY + 0.22, z, SH1 - SH0, SD, 0.12, "#c99a6b", top="#ddb487")
        # label board on the front edge, at the left end
        out.append(on_rwall(SH0 + 0.08, SY + 0.22 + SD + 0.01, z + 0.02,
            f'<rect x="0" y="0" width="64" height="22" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="2"/>' +
            (inner or f'<text x="32" y="16" text-anchor="middle" font-size="14" font-weight="900" fill="#6b4529">{label}</text>')))
    def place(items, z, k=1.15, tagw=50):
        """In this overview the shelves are just pictures; prices are in the front view."""
        n = len(items)
        for i, (kind, price) in enumerate(items):
            x = SH0 + 1.75 + i * (SH1 - SH0 - 2.2) / (n - 1)
            sx, sy = P(x, SY + 0.22 + SD * 0.45, z + 0.12)
            out.append(item_pic(kind, sx, sy, k))
    for name, z in levels:
        shelf(z, name)
        place(shelf_items[name], z)
    # glass case (hearts only) on the top shelf
    gz0, gz1 = 4.35, 5.45
    shelf(gz0, "", "#fde3ea", "#e0485a",
          '<path transform="translate(32,12) scale(0.7)" d="M0,9 C-14,0 -12,-12 -5,-12 C-2,-12 0,-9 0,-7 C0,-9 2,-12 5,-12 C12,-12 14,0 0,9 Z" fill="#e0485a"/>')
    poly(pts((SH0, SY + 0.23, gz0 + 0.12), (SH1, SY + 0.23, gz0 + 0.12), (SH1, SY + 0.23, gz1), (SH0, SY + 0.23, gz1)), "#fde3ea", 'opacity="0.95"')
    place(case_items, gz0, 1.25, 44)
    gy = SY + 0.22 + SD
    poly(pts((SH0, gy, gz0 + 0.12), (SH1, gy, gz0 + 0.12), (SH1, gy, gz1), (SH0, gy, gz1)), "#dff0ff", 'opacity="0.22" stroke="#ffffff" stroke-width="2.5"')
    poly(pts((SH1, SY + 0.22, gz0 + 0.12), (SH1, gy, gz0 + 0.12), (SH1, gy, gz1), (SH1, SY + 0.22, gz1)), "#dff0ff", 'opacity="0.35" stroke="#ffffff" stroke-width="2"')
    box(SH0 - 0.05, SY + 0.2, gz1, SH1 - SH0 + 0.1, SD + 0.06, 0.08, "#f6c859")
    for x in (SH0 + 1.0, SH0 + 3.4):
        poly(pts((x, gy + 0.01, gz1 - 0.1), (x + 0.3, gy + 0.01, gz1 - 0.1), (x - 0.1, gy + 0.01, gz0 + 0.35), (x - 0.4, gy + 0.01, gz0 + 0.35)), "#ffffff", 'opacity="0.4"')

    # Muffy, the shopkeeper, behind her counter on the left
    mx_, my_ = P(2.15, 2.3, 0)
    out.append(muffy(mx_, my_, 0.37, "wave", hat=True, scarf=True))
    CX0, CX1, CY0, CY1, PZc = 0.6, 3.55, 3.0, 3.95, 1.55
    box(CX0, CY0, 0, CX1 - CX0, CY1 - CY0, PZc, "#b98757", top="#d6a777")
    for k in range(1, 6):
        x = CX0 + k * (CX1 - CX0) / 6
        out.append(f'<polyline points="{pts((x, CY1 + 0.01, 0.05), (x, CY1 + 0.01, 1.5))}" stroke="#9a6c45" stroke-width="2" opacity="0.6"/>')
    for k in range(1, 3):
        y = CY0 + k * (CY1 - CY0) / 3
        out.append(f'<polyline points="{pts((CX1 + 0.01, y, 0.05), (CX1 + 0.01, y, 1.5))}" stroke="#8a5e3c" stroke-width="2" opacity="0.5"/>')
    # snow on the counter, dripping a bit over the front edge
    n = 10
    edge = [(CX1 - t / n * (CX1 - CX0), CY1, PZc - (0.13 if t % 2 else 0.04)) for t in range(n + 1)]
    poly(pts((CX0, CY0, PZc), (CX1, CY0, PZc), (CX1, CY1, PZc), *edge), "#ffffff", 'stroke="#dfe7f5" stroke-width="1.5"')
    for i in range(4):
        sx, sy = P(CX0 + 0.4 + i * 0.75, CY0 + 0.45, PZc)
        out.append(f'<ellipse cx="{sx:.0f}" cy="{sy - 3:.0f}" rx="15" ry="6" fill="#ffffff"/>')
    # on the counter: a red cash tin, a bell, a mini tree
    box(0.85, 3.15, PZc, 0.6, 0.45, 0.3, "#d9535f")
    bx_, by_ = P(2.0, 3.45, PZc)
    out.append(f'<path d="M{bx_ - 10:.0f},{by_ - 2:.0f} C{bx_ - 10:.0f},{by_ - 20:.0f} {bx_ + 10:.0f},{by_ - 20:.0f} {bx_ + 10:.0f},{by_ - 2:.0f} Z" fill="#f6c859" stroke="#c99526" stroke-width="1.5"/>'
               f'<rect x="{bx_ - 13:.0f}" y="{by_ - 3:.0f}" width="26" height="4" rx="2" fill="#c99526"/><circle cx="{bx_:.0f}" cy="{by_ - 21:.0f}" r="2.5" fill="#c99526"/>')
    sx, sy = P(3.05, 3.5, PZc)
    out.append(item_pic("flower:brad", sx, sy, 1.4))
    garland(lambda s, sag: (CX1 - s, CY1 + 0.02, 1.35 - sag), 4, CX1 - CX0, 0.28)
    # a crate of potted flowers on the ground in front of the shelves (more "Flori")
    box(5.2, 2.35, 0, 1.6, 0.9, 0.45, "#c99a6b", top="#8a5e3c")
    for i, fid in enumerate(("trandafir", "zambila", "mac")):
        sx, sy = P(5.5 + i * 0.5, 2.8, 0.45)
        out.append(f'<g transform="translate({sx:.0f},{sy:.0f}) scale(0.5)">{plant(fid)}</g>')

    # canopy: short, striped, snowy, scalloped edge with fairy lights
    rx0, rx1 = SX0 - 0.25, SX1 + 0.25
    for x in (SX0 + 0.05, SX1 - 0.1):
        out.append(f'<polyline points="{pts((x, SY + 0.22, PZ - 1.0), (x, RY - 0.1, RZ_FRONT - 0.05))}" stroke="#8a5e3c" stroke-width="6" stroke-linecap="round"/>')
    stripes = 14
    for k in range(stripes):
        a = rx0 + k * (rx1 - rx0) / stripes
        b = rx0 + (k + 1) * (rx1 - rx0) / stripes
        poly(pts((a, SY, RZ_BACK), (b, SY, RZ_BACK), (b, RY, RZ_FRONT), (a, RY, RZ_FRONT)), "#d9535f" if k % 2 == 0 else "#fbf3e4", 'stroke="#a83a45" stroke-opacity="0.25"')
    snow = [(rx0, SY, RZ_BACK + 0.02), (rx1, SY, RZ_BACK + 0.02)]
    for i in range(17):
        t = i / 16
        x = rx1 - t * (rx1 - rx0)
        yy = SY + (RY - SY) * (0.42 + 0.14 * (i % 2))
        snow.append((x, yy, RZ_BACK + (RZ_FRONT - RZ_BACK) * ((yy - SY) / (RY - SY)) + 0.02))
    poly(pts(*snow), "#ffffff", 'stroke="#dfe7f5" stroke-width="1.5"')
    poly(pts((rx1, SY, RZ_BACK), (rx1, RY, RZ_FRONT), (rx1, RY, RZ_FRONT - 0.15), (rx1, SY, RZ_BACK - 0.15)), "#8a3a44")
    for k in range(stripes):
        a = rx0 + k * (rx1 - rx0) / stripes
        b = rx0 + (k + 1) * (rx1 - rx0) / stripes
        p1, p2 = P(a, RY, RZ_FRONT), P(b, RY, RZ_FRONT)
        mxs, mys = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
        out.append(f'<path d="M{p1[0]:.1f},{p1[1]:.1f} L{p2[0]:.1f},{p2[1]:.1f} Q{mxs + 2:.1f},{mys + 30:.1f} {p1[0]:.1f},{p1[1]:.1f} Z" '
                   f'fill="{"#d9535f" if k % 2 == 0 else "#fbf3e4"}" stroke="#a83a45" stroke-width="1.5" stroke-opacity="0.5"/>')
    garland(lambda s, sag: (rx0 + s, RY + 0.02, RZ_FRONT - 0.05 - sag), 9, rx1 - rx0, 0.3)

    # presents in the snow (front right) and a snowman (front left)
    for (x, y, c, h) in ((8.2, 7.9, "#d9535f", 0.5), (8.9, 7.7, "#7ec8f0", 0.38), (8.5, 8.6, "#f6c859", 0.32)):
        floor_ellipse(x + 0.25, y + 0.25, 0, 0.45, "#000", 'opacity="0.1"')
        box(x, y, 0, 0.55, 0.55, h, c)
        out.append(f'<polyline points="{pts((x + 0.27, y, h), (x + 0.27, y + 0.55, h), (x + 0.27, y + 0.55, 0))}" stroke="#ffffff" stroke-width="4" fill="none"/>')
    sx, sy = P(2.9, 8.9, 0)
    floor_ellipse(2.9, 8.9, 0, 0.55, "#000", 'opacity="0.12"')
    out.append(f'<circle cx="{sx:.0f}" cy="{sy - 26:.0f}" r="30" fill="#ffffff" stroke="#d6def0" stroke-width="2"/>'
               f'<circle cx="{sx:.0f}" cy="{sy - 72:.0f}" r="21" fill="#ffffff" stroke="#d6def0" stroke-width="2"/>'
               f'<circle cx="{sx - 7:.0f}" cy="{sy - 76:.0f}" r="2.6" fill="#3d3550"/><circle cx="{sx + 7:.0f}" cy="{sy - 76:.0f}" r="2.6" fill="#3d3550"/>'
               f'<path d="M{sx:.0f},{sy - 70:.0f} l16,4 -16,3 Z" fill="#f08a4b"/>'
               f'<path d="M{sx - 20:.0f},{sy - 54:.0f} q20,10 40,0" stroke="#8fd0c0" stroke-width="8" fill="none" stroke-linecap="round"/>'
               f'<rect x="{sx - 16:.0f}" y="{sy - 102:.0f}" width="32" height="8" rx="3" fill="#3d3550"/><rect x="{sx - 11:.0f}" y="{sy - 122:.0f}" width="22" height="22" rx="3" fill="#3d3550"/>'
               f'<circle cx="{sx:.0f}" cy="{sy - 32:.0f}" r="2.6" fill="#3d3550"/><circle cx="{sx:.0f}" cy="{sy - 20:.0f}" r="2.6" fill="#3d3550"/>')

    if JOC:
        save("magazin.svg")
        return
    out.append(f'<rect width="{W}" height="{H}" fill="url(#warm)"/>')
    out.append(round_button(76, 214, "Clinica", back_arrow(76, 214)))
    out.append(wallet(1176, 170))
    out.append('<rect x="790" y="990" width="380" height="54" rx="27" fill="#fffaf2" opacity="0.92"/>'
               '<text x="980" y="1024" text-anchor="middle" font-size="18" font-weight="800" fill="#4a7f74">Atinge taraba ca să vezi rafturile</text>')
    save("magazin.svg")

# =====================================================================
# 5. MAGAZINUL, front view: tapping the stall zooms onto the shelves
# =====================================================================

def scene_shop_front():
    start("0 0 1200 945")
    out.append('<defs><filter id="bokeh" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="12"/></filter>'
               '<linearGradient id="panel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8f6240"/><stop offset="1" stop-color="#a87a52"/></linearGradient>'
               '<linearGradient id="case" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff1f5"/><stop offset="1" stop-color="#fbd9e3"/></linearGradient></defs>')
    out.append('<rect width="1200" height="945" fill="url(#bg)"/>')
    # behind the stall, out of focus: the clinic's warm windows
    out.append('<g filter="url(#bokeh)">')
    for x in (-40, 1130):
        out.append(f'<rect x="{x}" y="160" width="110" height="560" fill="#f3e7d6"/><rect x="{x + 20}" y="260" width="70" height="140" fill="#ffd98a"/>')
    out.append('</g>')
    snowfall(0, 0, 1200, 945, 70, 41)
    # back panel with vertical boards
    out.append('<rect x="60" y="150" width="1080" height="800" fill="url(#panel)"/>')
    for x in range(60, 1140, 54):
        out.append(f'<path d="M{x},150 L{x},945" stroke="#7a5236" stroke-width="2" opacity="0.5"/>')
    # posts with candy-cane stripes
    for x in (34, 1136):
        out.append(f'<rect x="{x}" y="120" width="30" height="830" fill="#fbf3e4" stroke="#a83a45" stroke-width="2"/>')
        for y in range(140, 945, 60):
            out.append(f'<path d="M{x},{y} L{x + 30},{y - 18} L{x + 30},{y + 6} L{x},{y + 24} Z" fill="#d9535f"/>')
    # sign
    out.append('<rect x="110" y="170" width="280" height="64" rx="14" fill="#fbf3e4" stroke="#d9535f" stroke-width="5"/>'
               '<text x="250" y="213" text-anchor="middle" font-size="34" font-weight="900" fill="#b8405e">Magazinul</text>')
    # speech bubble
    if not JOC: out.append('<rect x="170" y="256" width="300" height="84" rx="24" fill="#ffffff" stroke="#e9d9bd" stroke-width="3"/>'
               '<path d="M330,338 L306,372 L350,338 Z" fill="#ffffff" stroke="#e9d9bd" stroke-width="3"/><path d="M328,336 L352,336" stroke="#ffffff" stroke-width="6"/>'
               '<text x="320" y="291" text-anchor="middle" font-size="21" font-weight="800" fill="#5b4a3a">Ce-ți place azi,</text>'
               '<text x="320" y="321" text-anchor="middle" font-size="21" font-weight="800" fill="#5b4a3a">Dr. Maria?</text>')
    # Muffy behind the counter
    out.append(muffy(262, 900, 0.72, "wave", hat=True, scarf=True))
    # counter with snow and a garland
    out.append('<rect x="64" y="742" width="400" height="210" fill="#b98757"/>')
    for x in range(64, 464, 50):
        out.append(f'<path d="M{x},742 L{x},945" stroke="#9a6c45" stroke-width="2.5" opacity="0.6"/>')
    out.append('<path d="M58,742 C90,716 140,730 170,722 C210,712 250,730 290,720 C330,710 380,728 410,720 C440,714 460,726 470,742 '
               'L470,756 Q456,770 446,756 Q430,772 414,756 Q396,774 380,756 L300,756 Q286,776 270,756 L180,756 Q164,772 150,756 L90,756 Q74,770 58,756 Z" fill="#ffffff" stroke="#dfe7f5" stroke-width="2"/>')
    out.append('<path d="M70,790 Q160,830 260,790 Q360,830 458,790" stroke="#2f5d45" stroke-width="3" fill="none"/>')
    for i, t in enumerate(range(0, 11)):
        x = 70 + t * 38.8
        y = 790 + 22 * math.sin(math.pi * ((x - 70) / 194 % 1))
        c = LIGHTS[i % len(LIGHTS)]
        out.append(f'<circle cx="{x:.0f}" cy="{y + 6:.0f}" r="13" fill="{c}" opacity="0.35" filter="url(#blur2)"/><circle cx="{x:.0f}" cy="{y + 6:.0f}" r="5.5" fill="{c}"/>')
    out.append('<rect x="90" y="700" width="70" height="44" rx="6" fill="#d9535f" stroke="#a83a45" stroke-width="2"/>' + coin(125, 722, 12))

    # shelves on the right: glass case (hearts) on top, then Muffy, Camera, Flori
    L, R = 490, 1110
    shelf_items = {
        "Muffy": [("fundita", ("b", 20)), ("perna", ("b", 35)), ("jucarie", ("b", 25)), ("pelerina", ("b", 110))],
        "Camera": [("lampa", ("b", 40)), ("covor", ("b", 60)), ("tablou", ("b", 95)), ("fotoliu", ("b", 140))],
        "Flori": [("flower:lalea", ("b", 15)), ("flower:narcisa", ("b", 15)), ("flower:gerbera", ("b", 30)), ("flower:camelie", ("b", 95))],
    }
    xs = [672, 810, 948, 1062]
    def plank(y):
        out.append(f'<rect x="{L}" y="{y}" width="{R - L}" height="18" rx="3" fill="#ddb487" stroke="#a87a52" stroke-width="2"/>'
                   f'<rect x="{L}" y="{y + 18}" width="{R - L}" height="8" fill="#000" opacity="0.15"/>')
    def label(y, text, fill="#e3c08f", stroke="#b8794e", inner=None, w=104):
        """Name board nailed to the left end of the shelf's front edge."""
        out.append(f'<rect x="{L + 8}" y="{y - 6}" width="{w}" height="34" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="2.5"/>'
                   f'<circle cx="{L + 16}" cy="{y + 11}" r="2.5" fill="{stroke}"/><circle cx="{L + w}" cy="{y + 11}" r="2.5" fill="{stroke}"/>' +
                   (inner or f'<text x="{L + 8 + w / 2}" y="{y + 18}" text-anchor="middle" font-size="20" font-weight="900" fill="#6b4529">{text}</text>'))
    def items(y, lst, k=2.1, tagw=78):
        if JOC:
            return
        for x, (kind, price) in zip(xs, lst):
            op = "" if affordable(price) else ' opacity="0.38"'
            out.append(f'<g{op}>{item_pic(kind, x, y, k)}</g>')
            out.append(f'<g{op}>{price_tag(x, y + 11, price, tagw).replace("font-size=\"15\"", "font-size=\"19\"")}</g>')
    # glass case
    cy0, cy1 = 172, 352
    out.append(f'<rect x="{L - 6}" y="{cy0 - 14}" width="{R - L + 12}" height="18" rx="5" fill="#f6c859" stroke="#c99526" stroke-width="2"/>')
    out.append(f'<rect x="{L}" y="{cy0}" width="{R - L}" height="{cy1 - cy0}" fill="url(#case)"/>')
    for x, (kind, price) in ([] if JOC else zip((700, 860, 1020), [("scrisoare", ("h", 3)), ("glob", ("h", 4)), ("coronita", ("h", 6))])):
        op = "" if affordable(price) else ' opacity="0.38"'
        out.append(f'<ellipse cx="{x}" cy="{cy1 - 6}" rx="52" ry="9" fill="#e7b9c4" opacity="0.6"/>')
        out.append(f'<g{op}>{item_pic(kind, x, cy1 - 8, 2.5)}</g>')
        out.append(f'<g{op}>{price_tag(x, cy1 - 112 - 20, price, 70).replace("font-size=\"15\"", "font-size=\"19\"")}</g>')
    # glass with glints, and its little label
    out.append(f'<rect x="{L}" y="{cy0}" width="{R - L}" height="{cy1 - cy0}" fill="#dff0ff" opacity="0.18" stroke="#ffffff" stroke-width="4"/>')
    for x in (560, 780, 1000):
        out.append(f'<path d="M{x},{cy0 + 12} L{x + 26},{cy0 + 12} L{x - 34},{cy1 - 12} L{x - 60},{cy1 - 12} Z" fill="#ffffff" opacity="0.35"/>')
    plank(cy1)
    label(cy1, "", "#fde3ea", "#e0485a",
          f'<path transform="translate({L + 30},{cy1 + 12}) scale(0.85)" d="M0,9 C-14,0 -12,-12 -5,-12 C-2,-12 0,-9 0,-7 C0,-9 2,-12 5,-12 C12,-12 14,0 0,9 Z" fill="#e0485a"/>'
          f'<text x="{L + 104}" y="{cy1 + 18}" text-anchor="middle" font-size="17" font-weight="900" fill="#b8405e">inimioare</text>', w=150)
    for name, y in (("Muffy", 500), ("Camera", 650), ("Flori", 800)):
        plank(y)
        items(y, shelf_items[name])
        label(y, name)
    if not JOC:
        out.append('<rect x="640" y="862" width="420" height="56" rx="28" fill="#8fd0c0" stroke="#ffffff" stroke-width="3"/>'
                   '<text x="850" y="898" text-anchor="middle" font-size="21" font-weight="900" fill="#ffffff">Toate cele 25 de flori  →</text>')
    # canopy across the top, drawn last so it overlaps the panel
    for k in range(12):
        x = k * 100
        out.append(f'<path d="M{x},0 L{x + 100},0 L{x + 100},130 L{x},130 Z" fill="{"#d9535f" if k % 2 == 0 else "#fbf3e4"}"/>')
        out.append(f'<path d="M{x},130 L{x + 100},130 Q{x + 50},176 {x},130 Z" fill="{"#d9535f" if k % 2 == 0 else "#fbf3e4"}" stroke="#a83a45" stroke-width="1.5" stroke-opacity="0.5"/>')
    out.append('<path d="M0,0 L1200,0 L1200,40 C1140,64 1080,38 1010,58 C940,76 880,44 800,60 C720,76 650,42 580,58 C500,74 440,44 360,60 C290,74 220,44 150,58 C90,70 40,50 0,60 Z" fill="#ffffff"/>')
    out.append('<path d="M0,134 Q50,158 100,134 Q150,158 200,134 Q250,158 300,134 Q350,158 400,134 Q450,158 500,134 Q550,158 600,134 Q650,158 700,134 Q750,158 800,134 Q850,158 900,134 Q950,158 1000,134 Q1050,158 1100,134 Q1150,158 1200,134" stroke="#2f5d45" stroke-width="3" fill="none"/>')
    for i in range(24):
        x = 25 + i * 50
        y = 134 + 12 * (1 if i % 2 == 0 else 0) + 4
        c = LIGHTS[i % len(LIGHTS)]
        out.append(f'<circle cx="{x}" cy="{y}" r="13" fill="{c}" opacity="0.35" filter="url(#blur2)"/><circle cx="{x}" cy="{y}" r="5.5" fill="{c}"/>')
    if not JOC:
        out.append(round_button(76, 70, "Afară", back_arrow(76, 70), r=34))
        out.append(wallet(1176, 24))
    save("magazin_rafturi.svg")


if __name__ == "__main__":
    scene_garden()
    scene_closeup()
    scene_catalogue()
    scene_shop()
    scene_shop_front()
