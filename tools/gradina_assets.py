"""Turns the garden + shop concept art into game assets.

Run from the repo root:  python tools/gradina_assets.py

Writes to assets/:
    gradina.svg            the greenhouse room (no pots: the game draws those)
    gradina_aproape.svg    the blurred background of the close-up (bench + bokeh)
    magazin.svg            the Christmas stall in front of the clinic (overview)
    magazin_rafturi.svg    the stall seen from the front, empty shelves (the game puts the items on them)
    muffy_gradina.svg      Muffy with her watering can, facing left
    gradina.json           everything the game composes at runtime: the 26 plants at each growth
                           stage, the pots, the shop items, Muffy's accessories, names and prices

Why JSON and not one picture per flower: 26 plants x 3 stages x 4 pot colours would be
~300 files. Instead the game keeps small drawing pieces and stacks them (pot + plant),
the same way a paper doll gets different clothes.
"""
import json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "concept" / "tools"))
import garden_shop as gs                       # noqa: E402
from flowers import FLOWERS, TREE, plant       # noqa: E402

gs.JOC = True
gs.scene_garden()
gs.scene_closeup()
gs.scene_shop()
gs.scene_shop_front()

# ---------- Muffy with the watering can, mirrored so she faces the pots ----------
m = gs.muffy(390, 878, 1, "can", mirror=True)
(ROOT / "assets" / "muffy_gradina.svg").write_text(
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="20 130 610 780">{m}</svg>\n', encoding="utf-8")


def fragment(draw):
    """Runs a drawing function of garden_shop and returns what it drew, as one string."""
    gs.out.clear()
    draw()
    return "".join(gs.out)


# ---------- pots in the greenhouse: the soil centre is (0, 0) ----------
def iso_pot(color):
    def d():
        gs.OX, gs.OY = 0, 0.94 * gs.ZU        # move the camera so the soil lands on (0, 0)
        gs.floor_ellipse(0.1, 0.1, 0.12, 0.7, "#000", 'opacity="0.13"')
        c = gs.POT_COLORS[color]
        gs.cylinder(0, 0, 0.12, 0.56, 0.66, c, taper=0.78)
        gs.cylinder(0, 0, 0.78, 0.66, 0.16, gs.shade(c, 1.08))
        if color == "pink":
            gs.out.append(gs.heart(0, 30, 0.8, "#ffffff").replace('fill="#ffffff"', 'fill="#ffffff" opacity="0.8"', 1))
        if color == "mint":
            gs.out.append('<g transform="translate(0,30) scale(0.5)" fill="#ffffff" opacity="0.85"><ellipse cx="0" cy="6" rx="10" ry="8"/><circle cx="-11" cy="-6" r="4.5"/><circle cx="-4" cy="-12" r="4.5"/><circle cx="4" cy="-12" r="4.5"/><circle cx="11" cy="-6" r="4.5"/></g>')
    s = fragment(d)
    gs.OX, gs.OY = 600, 560
    return s.replace('id="cyl', f'id="{color}cyl').replace('url(#cyl', f'url(#{color}cyl')


def soil(dry):
    c = "#a58262" if dry else "#5e4433"
    s = f'<ellipse cx="0" cy="0" rx="{0.55 * gs.U:.1f}" ry="{0.55 * gs.U / 2:.1f}" fill="{c}"/>'
    if dry:
        s += '<path d="M-16,0 l7,-3 5,4 6,-2 M4,6 l6,-3 6,2" stroke="#7d5f45" stroke-width="1.4" fill="none"/>'
    return s


# ---------- the big pot of the close-up, seen from the front: soil centre is (0, 0) ----------
def front_pot(color):
    c = gs.POT_COLORS[color]
    light, mid, dark, line = gs.shade(c, 1.25), c, gs.shade(c, 0.85), gs.shade(c, 0.7)
    g = f"fp{color}"
    deco = ""
    if color == "pink":
        deco = gs.heart(0, 140, 3.2, "#ffffff").replace('fill="#ffffff"', 'fill="#ffffff" opacity="0.85"', 1)
    elif color == "mint":
        deco = '<g transform="translate(0,140) scale(2.6)" fill="#ffffff" opacity="0.85"><ellipse cx="0" cy="6" rx="10" ry="8"/><circle cx="-11" cy="-6" r="4.5"/><circle cx="-4" cy="-12" r="4.5"/><circle cx="4" cy="-12" r="4.5"/><circle cx="11" cy="-6" r="4.5"/></g>'
    elif color == "cream":
        deco = '<path d="M-150,110 Q-75,90 0,110 T150,110" stroke="#8fd0c0" stroke-width="10" fill="none" opacity="0.8"/>'
    else:
        deco = '<path d="M-148,96 L148,96" stroke="#c46f45" stroke-width="6" opacity="0.5"/>'
    return (f'<defs><linearGradient id="{g}" x1="0" x2="1"><stop offset="0" stop-color="{light}"/><stop offset="0.55" stop-color="{mid}"/><stop offset="1" stop-color="{dark}"/></linearGradient></defs>'
            f'<ellipse cx="0" cy="270" rx="210" ry="26" fill="#000" opacity="0.22"/>'
            f'<path d="M-160,40 L160,40 L128,254 C126,266 -126,266 -128,254 Z" fill="url(#{g})" stroke="{line}" stroke-width="3"/>'
            f'<rect x="-182" y="-4" width="364" height="58" rx="16" fill="{gs.shade(c, 1.12)}" stroke="{line}" stroke-width="3"/>'
            f'<path d="M-160,14 L160,14" stroke="#ffffff" stroke-width="4" opacity="0.5"/>'
            f'<ellipse cx="0" cy="-2" rx="168" ry="20" fill="#5e4433"/>'
            f'<ellipse cx="-30" cy="-6" rx="120" ry="10" fill="#7a5a44" opacity="0.6"/>'
            f'{deco}<path d="M-110,68 L-92,228" stroke="#ffffff" stroke-width="10" opacity="0.25" stroke-linecap="round"/>')


# ---------- names, a short line about each flower, prices ----------
DESPRE = {
    "lalea": "vestitoarea primăverii", "trandafir": "regina florilor", "orhidee": "eleganță tropicală",
    "crin": "parfum de vară", "bujor": "pufoasă ca un nor roz", "lotus": "floarea care iese curată din apă",
    "soarelui": "se uită mereu după soare", "lavanda": "miroase a vacanță", "hortensie": "un buchet într-o singură floare",
    "magnolie": "flori mari pe crengi goale", "cires": "zăpada roz a Japoniei", "camelie": "petale perfect așezate",
    "dalie": "ca un artificiu de petale", "gardenie": "albă și catifelată", "iasomie": "stele mici și parfumate",
    "zambila": "un turn de clopoței parfumați", "narcisa": "o trompetă aurie", "iris": "curcubeul florilor",
    "gerbera": "zâmbetul din vază", "anemona": "floarea vântului", "liliac": "parfumul lui mai",
    "mac": "roșu ca un fluture", "craciunita": "steaua Crăciunului", "lacramioare": "clopoței albi de noroc",
    "ghiocel": "primul care iese din zăpadă", "brad": "mirosul de Crăciun",
}

plante = {}
for fl in FLOWERS + [TREE]:
    tip, suma = gs.price_of(fl)
    plante[fl["id"]] = {
        "nume": fl["name"], "despre": DESPRE[fl["id"]],
        "pret": {"banuti" if tip == "b" else "inimioare": suma},
        "boboc": plant(fl["id"], "bud"), "floare": plant(fl["id"], "bloom"),
    }

# ---------- shop items (the first 11; the rest are recipes in tools/decor_noi.py) ----------
OBIECTE = {
    # id: (name, shelf, price, what happens when bought)
    "lampa": ("Lampă", "Camera", {"banuti": 40}, "Lampa e pe biroul din clinică!"),
    "covor": ("Covoraș", "Camera", {"banuti": 60}, "Covorașul e lângă patul de consultații!"),
    "tablou": ("Tablou", "Camera", {"banuti": 95}, "Tabloul e pe peretele clinicii!"),
    "fotoliu": ("Fotoliu", "Camera", {"banuti": 140}, "Fotoliul te așteaptă în colțul clinicii!"),
    "fundita": ("Fundiță", "Muffy", {"banuti": 20}, "Muffy poartă fundița! Uite ce bine îi stă."),
    "perna": ("Pernuță", "Muffy", {"banuti": 35}, "Pernuța e lângă culcușul lui Muffy!"),
    "jucarie": ("Ghem de lână", "Muffy", {"banuti": 25}, "Muffy are un ghem nou de joacă!"),
    "pelerina": ("Pelerină", "Muffy", {"banuti": 110}, "Muffy poartă pelerina! E o super-asistentă."),
    "scrisoare": ("Scrisoare de la Theo", "Vitrina", {"inimioare": 3}, ""),
    "glob": ("Glob de zăpadă", "Vitrina", {"inimioare": 4}, "Globul de zăpadă e pe pervazul clinicii!"),
    "coronita": ("Coroniță", "Vitrina", {"inimioare": 6}, "Muffy poartă coronița! Regina clinicii."),
}
from decor_noi import CAMERA, MUFFY, MUFFY_CAMERA, ORDINE, SLOT_VECHI, icon_din   # noqa: E402

RAFT = {cheie: raft for raft, lista in ORDINE.items() for cheie in lista}
obiecte = {k: {"nume": n, "raft": RAFT[k], "slot": SLOT_VECHI[k], "pret": p, "mesaj": msg, "svg": gs.item_pic(k, 0, 0, 1.0)}
           for k, (n, r, p, msg) in OBIECTE.items()}
for o in CAMERA + MUFFY_CAMERA:
    obiecte[o["id"]] = {"nume": o["nume"], "raft": RAFT[o["id"]], "slot": o["slot"], "pret": o["pret"],
                        "mesaj": o["mesaj"], "svg": o["pic"], **({"k": o["k"]} if "k" in o else {})}
for m in MUFFY:
    obiecte[m["id"]] = {"nume": m["nume"], "raft": RAFT[m["id"]], "slot": m["slot"], "pret": m["pret"],
                        "mesaj": m["mesaj"], "svg": icon_din(m), "pe_muffy": True}
for k in ("fundita", "coronita", "pelerina"):
    obiecte[k]["pe_muffy"] = True

# ---------- Muffy's accessories, in the coordinates of assets/muffy.svg ----------
ACCESORII = {
    # drawn after everything else (on top)
    "fundita": '<g transform="translate(292,262) rotate(-32) scale(0.8)"><path d="M0,0 C-30,-40 -70,-28 -60,4 C-70,34 -30,42 0,0 Z" fill="#ef7f9b" stroke="#c45a78" stroke-width="5"/>'
               '<path d="M0,0 C30,-40 70,-28 60,4 C70,34 30,42 0,0 Z" fill="#ef7f9b" stroke="#c45a78" stroke-width="5"/>'
               '<circle cx="0" cy="0" r="15" fill="#f59ab5" stroke="#c45a78" stroke-width="5"/><path d="M-44,-6 q10,-10 22,-6 M44,-6 q-10,-10 -22,-6" stroke="#ffffff" stroke-width="4" fill="none" opacity="0.7"/></g>',
    "coronita": '<g transform="translate(390,292)"><path d="M-64,0 L-72,-70 L-34,-34 L0,-84 L34,-34 L72,-70 L64,0 Z" fill="#f6c859" stroke="#c99526" stroke-width="6" stroke-linejoin="round"/>'
                '<rect x="-66" y="-8" width="132" height="16" rx="6" fill="#e9b53f" stroke="#c99526" stroke-width="5"/>'
                '<circle cx="0" cy="-30" r="10" fill="#e0485a"/><circle cx="-38" cy="-16" r="7" fill="#7ec8f0"/><circle cx="38" cy="-16" r="7" fill="#7ec8f0"/>'
                '<circle cx="-72" cy="-70" r="7" fill="#fff3c4"/><circle cx="72" cy="-70" r="7" fill="#fff3c4"/><circle cx="0" cy="-84" r="7" fill="#fff3c4"/></g>',
    "PF": '<circle cx="390" cy="590" r="16" fill="#f6c859" stroke="#c99526" stroke-width="4"/>',
    # drawn behind the body
    "PS": '<path d="M286,560 C226,690 214,820 236,890 L548,890 C570,820 556,690 494,560 Z" fill="#7d5cc8" stroke="#5b3f9a" stroke-width="6" stroke-linejoin="round"/>'
                      '<path d="M250,870 l20,-24 20,24 20,-24 20,24 20,-24 20,24 20,-24 20,24 20,-24 20,24 20,-24 20,24 20,-24 20,24" stroke="#f6c859" stroke-width="6" fill="none"/>',
}

ACCESORII = {
    "fundita": {"fata": ACCESORII["fundita"]},
    "coronita": {"fata": ACCESORII["coronita"]},
    "pelerina": {"fata": ACCESORII["PF"], "spate": ACCESORII["PS"]},
    **{m["id"]: {k: m[k] for k in ("fata", "spate") if k in m} for m in MUFFY},
}

date = {
    "ghivece": {c: iso_pot(c) for c in gs.POT_COLORS},
    "pamant": soil(False), "pamant_uscat": soil(True),
    "ghivece_mari": {c: front_pot(c) for c in gs.POT_COLORS},
    "rasad": plant("lalea", "sprout"), "rasad_insetat": plant("lalea", "sprout", droop=True),
    "plante": plante,
    "ordine": [fl["id"] for fl in FLOWERS] + ["brad"],
    "obiecte": obiecte,
    "accesorii": ACCESORII,
    "ordine_rafturi": ORDINE,
}
p = ROOT / "assets" / "gradina.json"
p.write_text(json.dumps(date, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print("gradina.json", round(p.stat().st_size / 1024), "KB")
