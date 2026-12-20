"""Generates concept/theo.svg: Theo in three hairstyles, same chibi style as Muffy and Maria.

Each character is drawn in its own local coordinates (origin = centre of the face) and
then placed with translate()/scale(). That is how sprites work in games: draw once,
position anywhere. Only the hair changes between the three versions.
"""
import math, random, sys
random.seed(3)

OUTLINE = "#5f5f6b"
SKIN_LINE = "#c99a80"

def curl(x, y, r, fill, line, hi):
    """One curl: a circle with a darker rim and a little spiral highlight."""
    a = random.uniform(0, 360)
    return (f'<g transform="translate({x:.1f},{y:.1f}) rotate({a:.0f})">'
            f'<circle r="{r:.1f}" fill="{fill}" stroke="{line}" stroke-width="1.6" stroke-opacity="0.6"/>'
            f'<path d="M{-r*0.45:.1f},0 a{r*0.45:.1f},{r*0.45:.1f} 0 1 1 {r*0.45:.1f},{r*0.45:.1f}" '
            f'stroke="{hi}" stroke-width="2.5" fill="none" stroke-linecap="round" opacity="0.6"/></g>')

def ears():
    return ''.join(f'<ellipse cx="{s*116}" cy="8" rx="16" ry="24" fill="#f2c9ad" stroke="{SKIN_LINE}" stroke-width="4"/>'
                   f'<path d="M{s*118},0 q{s*6},8 0,18" stroke="{SKIN_LINE}" stroke-width="3" fill="none"/>' for s in (-1, 1))

def hair_back(variant):
    if variant != "long":
        return ""
    out = ['<path d="M-150,60 C-180,-60 -130,-175 0,-178 C130,-175 180,-60 150,60 C120,80 -120,80 -150,60 Z" fill="#4a2f20"/>']
    # big curly mop behind the head: curls along an oval, down to the jaw
    for i in range(30):
        t = math.radians(-215 + i * 250 / 29)
        x, y = 150 * math.cos(t), -10 + 150 * math.sin(t)
        if y > 70:
            continue
        out.append(curl(x, y, random.uniform(30, 38), "#4a2f20", "#2f1c14", "#7a5238"))
    return "".join(out)

def hair_front(variant):
    if variant == "buzz":
        # buzz cut: a thin cap that follows the skull, with a fuzzy texture
        dots = "".join(f'<circle cx="{random.uniform(-100, 100):.0f}" cy="{random.uniform(-128, -96):.0f}" r="1.6" fill="#6b4e36" opacity="0.6"/>' for _ in range(70))
        return (f'<path d="M-121,-8 C-126,-104 -72,-142 0,-142 C72,-142 126,-104 121,-8 C116,-52 104,-76 86,-84 '
                f'C44,-96 -44,-96 -86,-84 C-104,-76 -116,-52 -121,-8 Z" fill="#9a7856" stroke="#6b4e36" stroke-width="4" stroke-linejoin="round"/>'
                + dots)
    if variant == "medium":
        # medium: short sides, wavy volume on top pushed forward (like the suit photo)
        return ('<path d="M-123,-4 C-134,-112 -84,-166 0,-168 C76,-172 132,-124 123,-4 C118,-48 110,-68 96,-78 '
                'C86,-58 64,-64 54,-84 C38,-66 8,-70 -4,-90 C-22,-70 -56,-70 -66,-90 C-84,-74 -108,-60 -123,-4 Z" '
                'fill="#7a5638" stroke="#4a3020" stroke-width="4" stroke-linejoin="round"/>'
                '<g stroke="#a07752" stroke-width="4" fill="none" stroke-linecap="round" opacity="0.8">'
                '<path d="M-70,-130 q20,-14 40,-2 q20,12 40,-2"/><path d="M-90,-104 q16,-12 30,0"/><path d="M40,-112 q20,-10 40,6"/></g>')
    # long curly: a solid cap, then curls falling on the forehead and over the temples
    out = ['<path d="M-128,10 C-140,-120 -80,-170 0,-170 C80,-170 140,-120 128,10 C118,-40 100,-70 70,-80 C30,-90 -30,-90 -70,-80 C-100,-70 -118,-40 -128,10 Z" fill="#553624"/>']
    for i, x in enumerate(range(-104, 112, 30)):
        y = -84 + 10 * math.sin(i * 1.7) + (14 if abs(x) < 40 else 0)
        out.append(curl(x, y, random.uniform(24, 30), "#553624", "#2f1c14", "#8a5e40"))
    for x, y in ((-60, -132), (-10, -140), (40, -136), (88, -120), (-104, -118)):
        out.append(curl(x, y, 30, "#553624", "#2f1c14", "#8a5e40"))
    for s in (-1, 1):
        for y in (-60, -20, 22):
            out.append(curl(s * (122 + random.uniform(-4, 6)), y, random.uniform(22, 28), "#4f3222", "#2f1c14", "#8a5e40"))
    return "".join(out)

def character(cx, cy, scale, variant):
    brow = {"buzz": "#7a5a40", "medium": "#5e4030", "long": "#3f281c"}[variant]
    s = [f'<g transform="translate({cx},{cy}) scale({scale})">']
    s.append(f'<ellipse cx="0" cy="610" rx="170" ry="20" fill="#6b5a6e" opacity="0.25" filter="url(#soft)"/>')
    s.append(hair_back(variant))
    # legs and sneakers
    s.append('<rect x="-52" y="480" width="44" height="120" rx="14" fill="#2d3550"/><rect x="8" y="480" width="44" height="120" rx="14" fill="#283049"/>')
    s.append(f'<path d="M-72,604 C-72,584 -52,580 -30,582 C-12,582 -4,590 -4,606 Z" fill="#fafafa" stroke="{OUTLINE}" stroke-width="4"/>'
             f'<path d="M4,606 C4,590 12,582 30,582 C52,580 72,584 72,604 Z" fill="#fafafa" stroke="{OUTLINE}" stroke-width="4"/>'
             '<path d="M-66,602 h58 M8,602 h58" stroke="#2d3550" stroke-width="5" stroke-linecap="round"/>')
    # neck
    s.append('<rect x="-28" y="96" width="56" height="74" rx="18" fill="#e9bca0"/>')
    # navy peacoat (like the winter photo) over a red sweater
    s.append(f'<path d="M-104,160 C-146,170 -160,206 -164,252 L-176,500 C-104,522 104,522 176,500 L164,252 C160,206 146,170 104,160 '
             f'L44,154 L0,236 L-44,154 Z" fill="url(#coat)" stroke="#1c2030" stroke-width="4" stroke-linejoin="round"/>')
    s.append('<path d="M-44,154 L0,236 L44,154 C28,172 -28,172 -44,154 Z" fill="#c8424c"/>'
             '<path d="M-30,166 Q0,184 30,166" stroke="#a8323c" stroke-width="7" fill="none" stroke-linecap="round"/>')
    s.append('<path d="M-44,154 L0,236 L-30,232 L-70,176 Z" fill="#3a4160" stroke="#1c2030" stroke-width="3" stroke-linejoin="round"/>'
             '<path d="M44,154 L0,236 L30,232 L70,176 Z" fill="#323856" stroke="#1c2030" stroke-width="3" stroke-linejoin="round"/>')
    for y in (280, 350, 420):
        s.append(f'<circle cx="-30" cy="{y}" r="7" fill="#1c2030"/><circle cx="30" cy="{y}" r="7" fill="#1c2030"/>')
    # Christmas touch: a red-and-white knitted scarf end hanging from the collar
    s.append('<path d="M40,170 L66,176 L60,290 L34,286 Z" fill="#d9535f" stroke="#a83a46" stroke-width="3" stroke-linejoin="round"/>'
             '<path d="M38,214 L64,218 M37,246 L62,250" stroke="#ffffff" stroke-width="7"/>'
             '<path d="M36,286 l-2,12 M44,288 l-1,12 M52,289 l0,12 M58,290 l1,11" stroke="#d9535f" stroke-width="4" stroke-linecap="round"/>')
    # left arm down
    s.append('<path d="M-122,176 C-150,240 -150,330 -136,400" stroke="#1c2030" stroke-width="62" fill="none" stroke-linecap="round"/>'
             '<path d="M-122,176 C-150,240 -150,330 -136,400" stroke="#3a4160" stroke-width="54" fill="none" stroke-linecap="round"/>')
    s.append(f'<ellipse cx="-134" cy="420" rx="22" ry="22" fill="#f2c9ad" stroke="{SKIN_LINE}" stroke-width="3"/>')
    # right arm bent up: thumbs-up, like in the first photo
    s.append('<path d="M122,176 C156,236 170,290 150,320 C140,334 126,320 132,270" stroke="#1c2030" stroke-width="62" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
             '<path d="M122,176 C156,236 170,290 150,320 C140,334 126,320 132,270" stroke="#323856" stroke-width="54" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    s.append(f'<rect x="108" y="224" width="46" height="40" rx="14" fill="#f2c9ad" stroke="{SKIN_LINE}" stroke-width="3"/>'
             f'<rect x="120" y="190" width="18" height="44" rx="9" fill="#f2c9ad" stroke="{SKIN_LINE}" stroke-width="3"/>'
             f'<path d="M110,238 h42 M110,250 h42" stroke="{SKIN_LINE}" stroke-width="2.5"/>')
    # head
    if variant != "long":
        s.append(ears())
    s.append(f'<path d="M-118,-8 C-118,-96 -64,-120 0,-120 C64,-120 118,-96 118,-8 C118,62 80,116 0,122 C-80,116 -118,62 -118,-8 Z" '
             f'fill="url(#skin)" stroke="{SKIN_LINE}" stroke-width="4"/>')
    # straight, strong eyebrows
    s.append(f'<path d="M-76,-30 Q-50,-40 -24,-34" stroke="{brow}" stroke-width="10" fill="none" stroke-linecap="round"/>'
             f'<path d="M24,-34 Q50,-40 76,-30" stroke="{brow}" stroke-width="10" fill="none" stroke-linecap="round"/>')
    # blue-grey eyes
    for x in (-48, 48):
        s.append(f'<ellipse cx="{x}" cy="10" rx="20" ry="25" fill="url(#irisT)"/>'
                 f'<ellipse cx="{x}" cy="12" rx="8" ry="12" fill="#1f2a33"/>'
                 f'<circle cx="{x - 7}" cy="0" r="7" fill="#ffffff"/><circle cx="{x + 7}" cy="22" r="3.2" fill="#ffffff"/>'
                 f'<path d="M{x - 24},-6 Q{x},-22 {x + 24},-6" stroke="#2a1d16" stroke-width="5" fill="none" stroke-linecap="round"/>')
    # nose, blush, a small half-smile
    s.append('<path d="M2,26 L-6,50 q8,7 16,0" stroke="#cf9378" stroke-width="3.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    s.append('<ellipse cx="-80" cy="54" rx="20" ry="10" fill="#f2a3b2" opacity="0.35"/><ellipse cx="80" cy="54" rx="20" ry="10" fill="#f2a3b2" opacity="0.35"/>')
    s.append('<path d="M-24,76 Q2,92 28,72" stroke="#a5545f" stroke-width="4.5" fill="none" stroke-linecap="round"/>')
    s.append(hair_front(variant))
    s.append('</g>')
    return "".join(s)

W, H = 1500, 1040
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Nunito, \'Trebuchet MS\', \'DejaVu Sans\', sans-serif">',
       '''<defs>
  <radialGradient id="bg" cx="50%" cy="45%" r="75%"><stop offset="0" stop-color="#fff8ef"/><stop offset="1" stop-color="#f3e6d8"/></radialGradient>
  <radialGradient id="irisT" cx="50%" cy="60%" r="60%"><stop offset="0" stop-color="#b9d0dc"/><stop offset="0.6" stop-color="#7f9db0"/><stop offset="1" stop-color="#3f5566"/></radialGradient>
  <linearGradient id="coat" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#424a6c"/><stop offset="0.7" stop-color="#363d5c"/><stop offset="1" stop-color="#2a3048"/></linearGradient>
  <linearGradient id="skin" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f8dcc8"/><stop offset="1" stop-color="#f0c8ac"/></linearGradient>
  <filter id="soft"><feGaussianBlur stdDeviation="8"/></filter>
</defs>''',
       f'<rect width="{W}" height="{H}" fill="url(#bg)"/>',
       '<g fill="#ffffff" opacity="0.9"><circle cx="90" cy="200" r="5"/><circle cx="520" cy="130" r="4"/><circle cx="1010" cy="170" r="5"/><circle cx="1420" cy="240" r="4"/><circle cx="700" cy="700" r="3"/></g>',
       '<text x="750" y="76" text-anchor="middle" font-size="50" font-weight="800" fill="#4a7f74">Theo · 3 coafuri</text>',
       '<text x="750" y="114" text-anchor="middle" font-size="21" font-weight="600" fill="#8a7b8c">concept personaj · v1</text>']

variants = [("buzz", "1 · tuns scurt"), ("medium", "2 · păr mediu"), ("long", "3 · păr lung, creț")]
for i, (v, label) in enumerate(variants):
    cx = 260 + i * 490
    svg.append(f'<circle cx="{cx}" cy="560" r="225" fill="#cfe0cb" opacity="0.55"/>')
    svg.append(character(cx, 340, 0.84, v))
    svg.append(f'<text x="{cx}" y="905" text-anchor="middle" font-size="28" font-weight="800" fill="#5b5266">{label}</text>')

# palette row
pal = [("#9a7856", "păr castaniu deschis"), ("#4a2f20", "bucle închise"), ("url(#irisT)", "ochi albastru-gri"),
       ("#363d5c", "palton bleumarin"), ("#c8424c", "pulover roșu")]
for i, (c, t) in enumerate(pal):
    x = 70 + i * 292
    svg.append(f'<circle cx="{x}" cy="980" r="18" fill="{c}" stroke="#5f5f6b" stroke-width="2.5"/>'
               f'<text x="{x + 28}" y="987" font-size="19" font-weight="600" fill="#5b5266">{t}</text>')
svg.append('</svg>')
open(sys.argv[1], "w", encoding="utf-8").write("\n".join(svg))
print("ok")
