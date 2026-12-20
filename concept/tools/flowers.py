"""The 25 flowers of Grădina (plus the little Christmas tree), drawn as vector "recipes".

Each flower is drawn in its own local coordinates: (0, 0) is the middle of the soil,
y grows DOWN (SVG rule), so the flower grows toward negative y. A flower is about
100 units tall at scale 1, so the same recipe works for a pot in the garden
(scale ~0.8), a card in the catalogue and the big close-up (scale ~4).

Instead of drawing 25 flowers by hand, they are built from a few "primitives"
(a ring of petals, a cup, a spike of florets, a ball of florets, bells...), each
with its own colours and numbers. That's the same trick games use for content:
one piece of code + a table of data = many different things.
"""
import math

GREEN, GREEN_D, GREEN_L = "#5a9a5b", "#3f7a47", "#8cc47e"


def f(v):
    return f"{v:.1f}"


def shade(hexc, k):
    r, g, b = (int(hexc[i:i + 2], 16) for i in (1, 3, 5))
    if k <= 1:
        r, g, b = (int(c * k) for c in (r, g, b))
    else:
        t = k - 1
        r, g, b = (int(c + (255 - c) * t) for c in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"


# ---------------- small building blocks ----------------

def stem(x0, y0, x1, y1, bend=0, c=GREEN_D, w=3.2):
    mx, my = (x0 + x1) / 2 + bend, (y0 + y1) / 2
    return f'<path d="M{f(x0)},{f(y0)} Q{f(mx)},{f(my)} {f(x1)},{f(y1)}" stroke="{c}" stroke-width="{w}" fill="none" stroke-linecap="round"/>'


def leaf(x, y, ang, L, W, c=GREEN, vein=True):
    """A pointed leaf growing from (x, y) at angle ang (0 = straight up, degrees)."""
    d = f"M0,0 C{f(W)},{f(-L * 0.3)} {f(W * 0.7)},{f(-L * 0.8)} 0,{f(-L)} C{f(-W * 0.7)},{f(-L * 0.8)} {f(-W)},{f(-L * 0.3)} 0,0 Z"
    s = f'<g transform="translate({f(x)},{f(y)}) rotate({f(ang)})"><path d="{d}" fill="{c}" stroke="{shade(c, 0.75)}" stroke-width="1"/>'
    if vein:
        s += f'<path d="M0,-2 L0,{f(-L * 0.85)}" stroke="{shade(c, 0.75)}" stroke-width="1" opacity="0.7"/>'
    return s + "</g>"


def petal(L, W, shape):
    """One petal pointing along +x from the centre."""
    if shape == "round":
        return f"M0,0 C{f(L * 0.2)},{f(-W)} {f(L * 1.05)},{f(-W)} {f(L)},0 C{f(L * 1.05)},{f(W)} {f(L * 0.2)},{f(W)} 0,0 Z"
    if shape == "heart":   # notched tip (poppy, cherry, anemone)
        return (f"M0,0 C{f(L * 0.2)},{f(-W)} {f(L * 0.9)},{f(-W * 1.1)} {f(L)},{f(-W * 0.3)} "
                f"L{f(L * 0.86)},0 L{f(L)},{f(W * 0.3)} C{f(L * 0.9)},{f(W * 1.1)} {f(L * 0.2)},{f(W)} 0,0 Z")
    # pointed
    return f"M0,0 Q{f(L * 0.45)},{f(-W)} {f(L)},0 Q{f(L * 0.45)},{f(W)} 0,0 Z"


def ring(cx, cy, n, L, W, c, shape="round", rot=0, squash=0.82, stroke=None, grad=True):
    """n petals around a centre. squash < 1 tilts the flower toward the viewer (3/4 view)."""
    sc = stroke or shade(c, 0.78)
    s = f'<g transform="translate({f(cx)},{f(cy)}) scale(1,{squash})">'
    d = petal(L, W, shape)
    for i in range(n):
        a = rot + i * 360 / n
        s += f'<path d="{d}" transform="rotate({f(a)})" fill="{c}" stroke="{sc}" stroke-width="1.1"/>'
        if grad:   # a lighter streak down the middle of each petal
            s += f'<path d="M{f(L * 0.15)},0 L{f(L * 0.8)},0" transform="rotate({f(a)})" stroke="{shade(c, 1.35)}" stroke-width="{f(max(1, W * 0.35))}" stroke-linecap="round" opacity="0.55"/>'
    return s + "</g>"


def dot(cx, cy, r, c, stroke=None):
    st = f' stroke="{stroke}" stroke-width="1"' if stroke else ""
    return f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="{c}"{st}/>'


def floret(cx, cy, r, c, n=4, center="#fff3b0"):
    return ring(cx, cy, n, r, r * 0.55, c, "round", rot=45, squash=0.9, grad=False) + dot(cx, cy, r * 0.22, center)


# ---------------- flower heads ----------------

def head_radial(spec, cx, cy):
    s = ""
    for (n, L, W, c, shape, rot) in spec["layers"]:
        s += ring(cx, cy, n, L, W, c, shape, rot, spec.get("squash", 0.82))
    cc = spec.get("center")
    if cc:
        r = spec.get("center_r", 5)
        s += dot(cx, cy, r, cc, shade(cc, 0.7))
        if spec.get("seeds"):   # sunflower seed dots
            for i in range(26):
                a, rr = i * 2.4, r * math.sqrt(i / 26) * 0.9
                s += dot(cx + rr * math.cos(a), cy + rr * math.sin(a) * 0.82, 0.9, shade(cc, 0.6))
        if spec.get("stamens"):
            for i in range(10):
                a = i * 36 * math.pi / 180
                s += dot(cx + r * 1.25 * math.cos(a), cy + r * 1.05 * math.sin(a), 1.1, spec["stamens"])
    if spec.get("cup"):   # daffodil trumpet
        c = spec["cup"]
        s += f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="8" ry="7" fill="{c}" stroke="{shade(c, 0.75)}" stroke-width="1.4"/>'
        s += f'<ellipse cx="{f(cx)}" cy="{f(cy - 1)}" rx="5.5" ry="4.5" fill="{shade(c, 0.85)}"/>'
        s += f'<path d="M{f(cx - 8)},{f(cy)} q2,-3 4,0 q2,-3 4,0 q2,-3 4,0 q2,-3 4,0" stroke="{shade(c, 1.2)}" stroke-width="1.4" fill="none"/>'
    return s


def head_cup(spec, cx, cy):
    """Tulip / poppy cup: back petal, two side petals, front petal."""
    c = spec["color"]; d = shade(c, 0.8); l = shade(c, 1.2)
    w, h = spec.get("w", 15), spec.get("h", 24)
    s = f'<path d="M{f(cx - w * 0.8)},{f(cy)} C{f(cx - w)},{f(cy - h)} {f(cx + w)},{f(cy - h)} {f(cx + w * 0.8)},{f(cy)} Z" fill="{d}"/>'
    s += f'<path d="M{f(cx)},{f(cy + h * 0.35)} C{f(cx - w * 1.4)},{f(cy + h * 0.2)} {f(cx - w * 1.3)},{f(cy - h * 0.9)} {f(cx - w * 0.5)},{f(cy - h * 1.05)} C{f(cx - w * 0.2)},{f(cy - h * 0.5)} {f(cx)},{f(cy)} {f(cx)},{f(cy + h * 0.35)} Z" fill="{c}" stroke="{d}" stroke-width="1"/>'
    s += f'<path d="M{f(cx)},{f(cy + h * 0.35)} C{f(cx + w * 1.4)},{f(cy + h * 0.2)} {f(cx + w * 1.3)},{f(cy - h * 0.9)} {f(cx + w * 0.5)},{f(cy - h * 1.05)} C{f(cx + w * 0.2)},{f(cy - h * 0.5)} {f(cx)},{f(cy)} {f(cx)},{f(cy + h * 0.35)} Z" fill="{c}" stroke="{d}" stroke-width="1"/>'
    s += f'<path d="M{f(cx)},{f(cy + h * 0.38)} C{f(cx - w * 0.9)},{f(cy + h * 0.2)} {f(cx - w * 0.7)},{f(cy - h * 0.75)} {f(cx)},{f(cy - h * 0.95)} C{f(cx + w * 0.7)},{f(cy - h * 0.75)} {f(cx + w * 0.9)},{f(cy + h * 0.2)} {f(cx)},{f(cy + h * 0.38)} Z" fill="{l}" stroke="{d}" stroke-width="1"/>'
    s += f'<path d="M{f(cx)},{f(cy + h * 0.25)} L{f(cx)},{f(cy - h * 0.7)}" stroke="{shade(c, 1.45)}" stroke-width="2.4" stroke-linecap="round" opacity="0.6"/>'
    if spec.get("open"):   # poppy: open bowl with a dark centre seen from above
        s += f'<ellipse cx="{f(cx)}" cy="{f(cy - h * 0.6)}" rx="{f(w * 0.45)}" ry="{f(h * 0.13)}" fill="#2b2433"/>'
    return s


def head_rose(spec, cx, cy):
    c = spec["color"]
    s = ring(cx, cy + 2, 5, spec.get("r", 17), 11, shade(c, 0.85), "round", 18, 0.72)
    s += ring(cx, cy, 5, spec.get("r", 17) * 0.72, 9, c, "round", 54, 0.75)
    s += f'<ellipse cx="{f(cx)}" cy="{f(cy - 2)}" rx="9" ry="7" fill="{shade(c, 1.12)}" stroke="{shade(c, 0.75)}" stroke-width="1.2"/>'
    s += f'<path d="M{f(cx - 5)},{f(cy - 1)} C{f(cx - 5)},{f(cy - 8)} {f(cx + 6)},{f(cy - 8)} {f(cx + 5)},{f(cy - 2)} C{f(cx + 4)},{f(cy + 2)} {f(cx - 2)},{f(cy + 2)} {f(cx - 1)},{f(cy - 3)} C{f(cx)},{f(cy - 5)} {f(cx + 2)},{f(cy - 4)} {f(cx + 1.5)},{f(cy - 2.5)}" stroke="{shade(c, 0.65)}" stroke-width="1.5" fill="none" stroke-linecap="round"/>'
    return s


def head_spike(spec, cx, cy, n=None):
    """Lavender, hyacinth, lilac: many small florets up a stalk."""
    c = spec["color"]; n = n or spec.get("n", 14)
    L = spec.get("len", 40); s = ""
    for i in range(n):
        t = i / (n - 1)
        y = cy - t * L
        rr = spec.get("r", 5) * (1.0 - 0.55 * t) * (spec.get("cone", 1))
        spread = spec.get("spread", 4) * (1 - 0.6 * t)
        for side in (-1, 1):
            x = cx + side * spread * (0.6 + 0.4 * ((i % 2) == 0))
            col = shade(c, 0.85 + 0.3 * ((i + (side > 0)) % 2))
            if spec.get("star"):
                s += ring(x, y, 5, rr, rr * 0.5, col, "pointed", i * 17, 0.9, grad=False) + dot(x, y, rr * 0.25, "#fff6d0")
            else:
                s += dot(x, y, rr, col, shade(c, 0.7))
    return s


def head_ball(spec, cx, cy):
    """Hydrangea: a ball of four-petal florets."""
    c = spec["color"]; R = spec.get("R", 17); s = dot(cx, cy, R, shade(c, 0.8))
    k = 0
    for ring_r, cnt in ((R * 0.72, 9), (R * 0.35, 5), (0, 1)):
        for i in range(cnt):
            a = i * 2 * math.pi / cnt + ring_r
            col = [c, shade(c, 1.2), spec.get("c2", shade(c, 0.9))][k % 3]; k += 1
            s += floret(cx + ring_r * math.cos(a), cy + ring_r * math.sin(a) * 0.85, 6.2, col)
    return s


def head_bells(spec, cx, cy):
    """Lily of the valley / snowdrop: white bells hanging from an arching stalk."""
    c = spec.get("color", "#fbfbf8"); n = spec.get("n", 5); s = ""
    s += f'<path d="M{f(cx)},{f(cy + 10)} C{f(cx)},{f(cy - 14)} {f(cx + 26)},{f(cy - 16)} {f(cx + 30)},{f(cy + 4)}" stroke="{GREEN_D}" stroke-width="2" fill="none"/>'
    for i in range(n):
        t = (i + 0.5) / n
        x = cx + 30 * t; y = cy - 12 * math.sin(math.pi * min(1, t * 1.1)) + 4
        r = spec.get("r", 5) * (1.1 - 0.35 * t)
        s += f'<path d="M{f(x)},{f(y)} l0,3" stroke="{GREEN_D}" stroke-width="1.2"/>'
        s += (f'<path d="M{f(x - r)},{f(y + 3 + r * 1.6)} C{f(x - r)},{f(y + 2)} {f(x + r)},{f(y + 2)} {f(x + r)},{f(y + 3 + r * 1.6)} '
              f'q{f(-r / 3)},{f(-r * 0.4)} {f(-r * 2 / 3)},0 q{f(-r / 3)},{f(-r * 0.4)} {f(-r * 2 / 3)},0 q{f(-r / 3)},{f(-r * 0.4)} {f(-r * 2 / 3)},0 Z" '
              f'fill="{c}" stroke="#c9cfd6" stroke-width="1"/>')
    return s


def head_snowdrop(spec, cx, cy):
    s = f'<path d="M{f(cx)},{f(cy + 6)} C{f(cx)},{f(cy - 6)} {f(cx + 10)},{f(cy - 8)} {f(cx + 12)},{f(cy - 2)}" stroke="{GREEN_D}" stroke-width="2" fill="none"/>'
    x, y = cx + 12, cy - 1
    s += f'<ellipse cx="{f(x)}" cy="{f(y + 1)}" rx="2.5" ry="2" fill="{GREEN_L}"/>'
    for dx, rot in ((-5, 18), (5, -18), (0, 0)):
        s += f'<ellipse cx="{f(x + dx * 0.9)}" cy="{f(y + 11)}" rx="4.6" ry="10" transform="rotate({rot} {f(x)} {f(y + 2)})" fill="#ffffff" stroke="#c9cfd6" stroke-width="1"/>'
    s += f'<path d="M{f(x - 2.5)},{f(y + 19)} q2.5,2 5,0" stroke="{GREEN}" stroke-width="2" fill="none"/>'
    return s


def head_orchid(spec, cx, cy):
    c = spec["color"]; lip = spec.get("lip", "#c2457a"); s = ""
    s += f'<path d="M{f(cx - 18)},{f(cy + 30)} C{f(cx - 20)},{f(cy - 8)} {f(cx + 8)},{f(cy - 14)} {f(cx + 26)},{f(cy + 2)}" stroke="{GREEN_D}" stroke-width="2.2" fill="none"/>'
    for (x, y, k) in ((cx - 10, cy - 4, 1.0), (cx + 10, cy - 6, 0.9), (cx + 26, cy + 6, 0.7)):
        sc = 10 * k
        s += f'<g transform="translate({f(x)},{f(y)})">'
        for a in (-90, 145, 35):      # 3 narrow sepals
            s += f'<ellipse cx="0" cy="{f(-sc * 0.9)}" rx="{f(sc * 0.38)}" ry="{f(sc * 0.9)}" transform="rotate({a + 90})" fill="{shade(c, 0.95)}" stroke="{shade(c, 0.75)}" stroke-width="0.9"/>'
        for side in (-1, 1):           # 2 broad petals
            s += f'<ellipse cx="{f(side * sc * 0.75)}" cy="{f(-sc * 0.15)}" rx="{f(sc * 0.82)}" ry="{f(sc * 0.72)}" fill="{c}" stroke="{shade(c, 0.75)}" stroke-width="0.9"/>'
        s += f'<path d="M{f(-sc * 0.35)},{f(sc * 0.05)} C{f(-sc * 0.5)},{f(sc * 0.8)} {f(sc * 0.5)},{f(sc * 0.8)} {f(sc * 0.35)},{f(sc * 0.05)} Z" fill="{lip}"/>'
        s += dot(0, -sc * 0.05, sc * 0.18, "#ffd36e")
        s += "</g>"
    return s


def head_lily(spec, cx, cy):
    c = spec["color"]; s = ring(cx, cy, 6, 20, 8.5, c, "pointed", -60, 0.78)
    if spec.get("spots"):
        for i in range(6):
            a = math.radians(-60 + i * 60)
            for k in (6, 10):
                s += dot(cx + k * math.cos(a), cy + k * math.sin(a) * 0.78, 0.9, spec["spots"])
    for i in range(6):
        a = math.radians(-120 + i * 12)
        x1, y1 = cx + 12 * math.cos(a), cy + 12 * math.sin(a)
        s += f'<path d="M{f(cx)},{f(cy)} L{f(x1)},{f(y1)}" stroke="#d9c76a" stroke-width="0.9"/>' + dot(x1, y1, 1.5, "#b5562f")
    return s


def head_iris(spec, cx, cy):
    c = spec["color"]; d = shade(c, 0.75); s = ""
    for a in (-35, 0, 35):   # falls (hanging petals)
        s += f'<path d="M0,0 C-8,6 -9,20 0,24 C9,20 8,6 0,0 Z" transform="translate({f(cx)},{f(cy)}) rotate({a})" fill="{c}" stroke="{d}" stroke-width="1"/>'
        s += f'<path d="M0,2 L0,11" transform="translate({f(cx)},{f(cy)}) rotate({a})" stroke="#ffd36e" stroke-width="2.4" stroke-linecap="round"/>'
    for a in (-22, 22, 0):   # standards (upright petals)
        s += f'<path d="M0,0 C-7,-6 -6,-18 0,-22 C6,-18 7,-6 0,0 Z" transform="translate({f(cx)},{f(cy)}) rotate({a})" fill="{shade(c, 1.15)}" stroke="{d}" stroke-width="1"/>'
    return s


def head_branch(spec, cx, cy):
    """Cherry blossom / magnolia / jasmine: flowers along a woody branch."""
    c = spec["color"]; s = ""
    s += f'<path d="M{f(cx - 2)},{f(cy + 30)} C{f(cx - 4)},{f(cy + 8)} {f(cx - 14)},{f(cy - 6)} {f(cx - 22)},{f(cy - 16)}" stroke="#7a5236" stroke-width="3" fill="none" stroke-linecap="round"/>'
    s += f'<path d="M{f(cx - 3)},{f(cy + 10)} C{f(cx + 6)},{f(cy - 2)} {f(cx + 14)},{f(cy - 8)} {f(cx + 22)},{f(cy - 18)}" stroke="#7a5236" stroke-width="2.4" fill="none" stroke-linecap="round"/>'
    spots = spec.get("spots", [(-22, -16), (-12, -4), (22, -18), (10, -6), (0, -12), (-4, 8)])
    for i, (x, y) in enumerate(spots):
        x, y = cx + x, cy + y
        if spec["form"] == "magnolia":
            s += head_cup({"color": c, "w": 7, "h": 13}, x, y + 4)
            s += f'<path d="M{f(x - 4)},{f(y + 8)} L{f(x + 4)},{f(y + 8)}" stroke="{spec.get("base", "#c45a8c")}" stroke-width="3" stroke-linecap="round"/>'
        elif spec["form"] == "star":
            s += ring(x, y, 5, 5.5, 2.6, c, "pointed", i * 20, 0.9, grad=False) + dot(x, y, 1.2, "#f3e6a0")
        else:
            s += ring(x, y, 5, 6.5, 3.6, c if i % 2 else shade(c, 1.12), "heart", i * 15, 0.88, grad=False) + dot(x, y, 1.6, "#d6577e")
    return s


def head_tree(spec, cx, cy):
    s = ""
    for i, (dy, hw, hh) in enumerate(((22, 26, 26), (8, 21, 22), (-6, 15, 18))):
        y0 = cy + dy
        s += f'<path d="M{f(cx - hw)},{f(y0)} Q{f(cx)},{f(y0 + 6)} {f(cx + hw)},{f(y0)} L{f(cx)},{f(y0 - hh)} Z" fill="{shade("#3f8a5c", 1 + i * 0.08)}" stroke="#2a6043" stroke-width="1.2"/>'
        s += f'<path d="M{f(cx - hw * 0.6)},{f(y0 - 4)} Q{f(cx)},{f(y0 + 1)} {f(cx + hw * 0.6)},{f(y0 - 8)}" stroke="#f6c859" stroke-width="1.4" fill="none"/>'
    for (x, y, c) in ((-14, 20, "#d9535f"), (10, 18, "#7ec8f0"), (-6, 6, "#f6c859"), (9, 2, "#ff9fc6"), (-2, -10, "#d9535f")):
        s += dot(cx + x, cy + y, 2.6, c)
    st = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5; r = 6 if i % 2 == 0 else 2.6
        st.append(f"{f(cx + r * math.cos(a))},{f(cy - 26 + r * math.sin(a))}")
    s += f'<polygon points="{" ".join(st)}" fill="#f6c859" stroke="#e0a63a" stroke-width="0.8"/>'
    return s


HEADS = {"radial": head_radial, "cup": head_cup, "rose": head_rose, "spike": head_spike, "ball": head_ball,
         "bells": head_bells, "snowdrop": head_snowdrop, "orchid": head_orchid, "lily": head_lily,
         "iris": head_iris, "branch": head_branch, "tree": head_tree}

# ---------------- the catalogue: 25 flowers + the Christmas tree ----------------
# price: bănuți (b) or inimioare (h). The rarest/most special ones cost hearts.

FLOWERS = [
    dict(id="lalea", name="Lalea", kind="cup", color="#e0485a", price=("b", 15)),
    dict(id="trandafir", name="Trandafir", kind="rose", color="#ef7f9b", price=("b", 30)),
    dict(id="orhidee", name="Orhidee", kind="orchid", color="#f3d7ee", lip="#b8407a", price=("b", 60), stalk=True),
    dict(id="crin", name="Crin", kind="lily", color="#fbf3f1", spots="#d0577a", price=("b", 45)),
    dict(id="bujor", name="Bujor", kind="radial", color="#f59ab5", price=("b", 50),
         layers=[(7, 17, 10, "#f07ca0", "round", 10), (7, 13, 8, "#f59ab5", "round", 35), (6, 9, 6, "#fbc0d2", "round", 5)], center="#fbd3df", center_r=4),
    dict(id="lotus", name="Lotus", kind="radial", color="#f4a6c0", price=("h", 3), squash=0.6,
         layers=[(8, 20, 7, "#f08fb1", "pointed", 0), (6, 15, 6, "#f7b9cf", "pointed", 30)], center="#f2d36b", center_r=5),
    dict(id="soarelui", name="Floarea-soarelui", kind="radial", color="#f6c445", price=("b", 25), tall=1.2,
         layers=[(18, 20, 4.5, "#f2b632", "pointed", 0), (18, 17, 4, "#f8cf4f", "pointed", 10)], center="#7a4a24", center_r=9, seeds=True),
    dict(id="lavanda", name="Lavandă", kind="spike", color="#9b82d6", price=("b", 20), n=12, len=34, r=3.2, spread=2.8, multi=3),
    dict(id="hortensie", name="Hortensie", kind="ball", color="#86a8ea", c2="#b39ae6", price=("b", 40)),
    dict(id="magnolie", name="Magnolie", kind="branch", form="magnolia", color="#fbeff3", base="#c4578e", price=("h", 2),
         spots=[(-20, -14), (18, -16), (2, -8)]),
    dict(id="cires", name="Floare de cireș", kind="branch", form="cherry", color="#f9c9d7", price=("h", 2)),
    dict(id="camelie", name="Camelie", kind="radial", color="#d94a5e", price=("b", 45),
         layers=[(6, 17, 10, "#cf3f55", "round", 0), (6, 12, 8, "#e0586b", "round", 30), (5, 7, 6, "#ea7a88", "round", 12)], center="#f6d25f", center_r=3, stamens="#f6d25f"),
    dict(id="dalie", name="Dalie", kind="radial", color="#f08a4b", price=("b", 40),
         layers=[(16, 19, 4.6, "#e9733b", "pointed", 0), (14, 14, 4, "#f39257", "pointed", 12), (12, 9, 3.4, "#f8b07b", "pointed", 4)], center="#f6d25f", center_r=2.5),
    dict(id="gardenie", name="Gardenie", kind="rose", color="#fbf8ee", price=("b", 35)),
    dict(id="iasomie", name="Iasomie", kind="branch", form="star", color="#ffffff", price=("b", 25),
         spots=[(-22, -16), (-14, -6), (-18, -20), (22, -18), (14, -10), (18, -22), (4, -2), (-4, 6)]),
    dict(id="zambila", name="Zambilă", kind="spike", color="#e78ac0", price=("b", 20), n=9, len=28, r=5, spread=4.5, star=True),
    dict(id="narcisa", name="Narcisă", kind="radial", color="#fbe9a0", price=("b", 15),
         layers=[(6, 15, 6.5, "#fbefb8", "pointed", -90)], cup="#f6b73c"),
    dict(id="iris", name="Iris", kind="iris", color="#7d5cc8", price=("b", 35)),
    dict(id="gerbera", name="Gerbera", kind="radial", color="#f2657e", price=("b", 30),
         layers=[(20, 19, 3.6, "#f0587a", "round", 0), (20, 14, 3, "#f57f95", "round", 9)], center="#5b3b2c", center_r=5.5, stamens="#f6d25f"),
    dict(id="anemona", name="Anemonă", kind="radial", color="#5b6fd8", price=("b", 30),
         layers=[(6, 17, 10, "#5b6fd8", "heart", 0)], center="#2b2433", center_r=6, stamens="#2b2433"),
    dict(id="liliac", name="Liliac", kind="spike", color="#b48ee0", price=("b", 35), n=11, len=26, r=6.5, spread=7, star=True),
    dict(id="mac", name="Mac", kind="radial", color="#e2382f", price=("b", 15), squash=0.75,
         layers=[(4, 17, 13, "#d92f2a", "heart", 45), (4, 13, 10, "#ea4a3c", "heart", 0)], center="#2b2433", center_r=5, stamens="#2b2433"),
    dict(id="craciunita", name="Crăciuniță", kind="radial", color="#d8343f", price=("b", 30),
         layers=[(6, 22, 7, "#c92a38", "pointed", 0), (6, 16, 6, "#e04452", "pointed", 30)], center="#f6d25f", center_r=3.5, stamens="#9cc45a"),
    dict(id="lacramioare", name="Lăcrămioare", kind="bells", color="#ffffff", price=("b", 25), n=6),
    dict(id="ghiocel", name="Ghiocel", kind="snowdrop", color="#ffffff", price=("b", 15), multi=3),
]
TREE = dict(id="brad", name="Brăduț", kind="tree", color="#3f8a5c", price=("b", 40))
BY_ID = {x["id"]: x for x in FLOWERS + [TREE]}


def big(svg, x, y, k=1.4):
    """Scale a flower head around its own centre: cute style = big heads on short stems."""
    return f'<g transform="translate({f(x)},{f(y)}) scale({k}) translate({f(-x)},{f(-y)})">{svg}</g>'


def plant(fid, stage="bloom", droop=False, ripple=0):
    """The whole plant (stem, leaves, head) for one growth stage, in local coordinates.
    stage: 'soil' | 'sprout' | 'bud' | 'bloom'.  droop=True: thirsty sprout."""
    sp = BY_ID[fid]
    c = sp["color"]
    if stage == "soil":
        return ""
    if stage == "sprout":
        lc = "#a9c46e" if droop else GREEN_L
        a = 70 if droop else 40
        return (stem(0, 0, 1, -16 if not droop else -12, -2, GREEN, 2.6) +
                leaf(1, -12 if droop else -15, -a, 11, 6, lc, False) + leaf(1, -12 if droop else -15, a, 11, 6, lc, False))
    if sp["kind"] == "tree":
        H = 30 if stage == "bud" else 58
        s = f'<rect x="-2.5" y="{-10}" width="5" height="10" fill="#7a5236"/>'
        if stage == "bud":
            return s + f'<path d="M-12,-8 Q0,-5 12,-8 L0,-34 Z" fill="#4f9a63" stroke="#2a6043" stroke-width="1"/>'
        return s + head_tree(sp, 0, -H + 20)
    H = 56 * sp.get("tall", 1)
    s = ""
    hx = 0
    if sp["kind"] in ("orchid",):
        s += stem(0, 0, -16, -H + 30, -4, GREEN_D, 2.4)
        s += leaf(0, 0, -62, 20, 9, GREEN, True) + leaf(0, 0, 62, 20, 9, GREEN, True) + leaf(0, 0, -20, 16, 8, GREEN_D, True)
        if stage == "bud":
            return s + dot(-16, -H + 28, 4, shade(c, 0.95), shade(c, 0.7)) + dot(-8, -H + 26, 3, GREEN_L)
        return s + big(head_orchid(sp, 2, -H + 2), -4, -H, 1.2)
    if sp["kind"] == "branch":
        s += f'<path d="M0,0 L-1,{f(-H * 0.35)}" stroke="#7a5236" stroke-width="3.6" stroke-linecap="round"/>'
        if stage == "bud":
            s += head_branch(dict(sp, form="none", spots=[]), 0, -H * 0.35 - 30)
            for x, y in ((-22, -16), (22, -18), (-12, -4), (10, -6)):
                s += f'<ellipse cx="{f(x)}" cy="{f(-H * 0.35 - 30 + y)}" rx="3" ry="4" fill="{shade(c, 0.95)}" stroke="{GREEN_D}" stroke-width="1"/>'
            return s
        return s + head_branch(sp, 0, -H * 0.35 - 30)
    if sp["kind"] in ("bells", "snowdrop"):
        n = sp.get("multi", 1)
        for i in range(n):
            ox = (i - (n - 1) / 2) * 10
            s += leaf(ox, 0, -8 + i * 8, 34, 6 if n > 1 else 9, GREEN, True)
        if stage == "bud":
            return s + stem(0, 0, 4, -30, 2) + f'<ellipse cx="6" cy="-28" rx="3" ry="5" fill="#eef5e8" stroke="{GREEN_D}" stroke-width="1"/>'
        if sp["kind"] == "bells":
            return s + stem(0, 0, -2, -26, 0) + big(head_bells(sp, -4, -36), -4, -30, 1.35)
        out = ""
        for i in range(n):
            ox = (i - (n - 1) / 2) * 11
            out += stem(ox, 0, ox, -34 + abs(i - 1) * 6, 0, GREEN_D, 2) + head_snowdrop(sp, ox, -38 + abs(i - 1) * 6)
        return s + out
    if sp["kind"] == "spike" and sp.get("multi"):
        for i, ox in enumerate((-9, 0, 9)):
            s += stem(0, 0, ox, -H * 0.55, ox * 0.2, GREEN, 2.2)
        s += leaf(0, 0, -30, 18, 3, GREEN, False) + leaf(0, 0, 30, 18, 3, GREEN, False) + leaf(0, 0, 0, 22, 3, GREEN, False)
        for ox in (-9, 0, 9):
            if stage == "bud":
                s += head_spike(dict(sp, color="#8f9f7e"), ox, -H * 0.55, 6)
            else:
                s += head_spike(sp, ox, -H * 0.55)
        return s
    # ordinary single flower on a stem
    hy = -H
    s += stem(0, 0, hx, hy + 6, 3)
    s += leaf(0, -6, -58, 24, 8) + leaf(1, -14, 54, 22, 7.5)
    if sp["kind"] == "cup" and sp["id"] == "lalea":
        s = stem(0, 0, hx, hy + 6, 3) + leaf(0, 0, -24, 40, 9) + leaf(0, 0, 26, 36, 8)
    if sp["kind"] == "radial" and sp["id"] == "craciunita":
        s += leaf(0, hy + 4, -110, 20, 9, GREEN_D) + leaf(0, hy + 4, 110, 20, 9, GREEN_D)
    if stage == "bud":
        bc = c if sp["kind"] not in ("spike",) else shade(c, 0.9)
        if sp["kind"] == "spike":
            return s + head_spike(dict(sp, color="#9fb98a"), hx, hy + 18, 6)
        return (s + f'<path d="M{hx - 7},{hy + 6} C{hx - 9},{hy - 6} {hx - 2},{hy - 14} {hx},{hy - 16} C{hx + 2},{hy - 14} {hx + 9},{hy - 6} {hx + 7},{hy + 6} Z" fill="{bc}" stroke="{shade(bc, 0.75)}" stroke-width="1"/>'
                f'<path d="M{hx - 7},{hy + 6} L{hx - 4},{hy - 5} L{hx},{hy + 4} L{hx + 4},{hy - 5} L{hx + 7},{hy + 6} Z" fill="{GREEN}"/>')
    if sp["kind"] == "spike":
        return s + big(head_spike(sp, hx, hy + 24), hx, hy + 24, 1.25)
    return s + big(HEADS[sp["kind"]](sp, hx, hy), hx, hy)
