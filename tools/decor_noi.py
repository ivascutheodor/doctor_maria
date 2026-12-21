"""The shop's bigger collection: 20 more things for the clinic and 20 more for Muffy.

Each thing is a small "recipe": a name, a price, the SLOT it goes in, and a drawing.

    slot  = where it goes. Only one thing per slot is out at a time (one rug on the floor,
            one hat on Muffy's head). Buying or putting on a new one puts the old one back
            in the cupboard ("dulap"), so nothing is lost and nothing piles up.
    pic   = the small shelf picture, in the shelf coordinates (-35..35 wide, standing on y=0).
            In the clinic the same picture is drawn bigger at the slot's place.
    fata  = (Muffy only) shapes drawn on top of her, in the coordinates of assets/muffy.svg
    spate = (Muffy only) shapes drawn behind her body (wings)
    icon  = (Muffy only) (cx, cy, scale): the shelf picture is the same drawing as on her,
            shrunk around (cx, cy). One drawing, two uses.

Muffy landmarks (assets/muffy.svg): head top (390, 290), ears up to y~190 at x 250 / 530,
eyes (322, 418) and (458, 418) radius ~42, nose (390, 475), chin/neck (390, 566),
left ear tip area (290, 250), body down to y~880.
"""

OUT = 'stroke-linejoin="round" stroke-linecap="round"'


def heart(x, y, s, fill, extra=""):
    return (f'<path transform="translate({x},{y}) scale({s})" d="M0,10 C-14,0 -14,-12 -6,-14 C-2,-15 0,-12 0,-10 '
            f'C0,-12 2,-15 6,-14 C14,-12 14,0 0,10 Z" fill="{fill}" {extra}/>')


def star(x, y, r, fill, stroke="none", sw=0):
    import math
    p = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        p.append(f"{x + rr * math.cos(a):.1f},{y + rr * math.sin(a):.1f}")
    return f'<polygon points="{" ".join(p)}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>'


# ======================================================================================
# CLINIC (room) — slot places are in js/decor.js (LOCURI)
# ======================================================================================
def rug(fill, line, inner=""):
    return (f'<ellipse cx="0" cy="-8" rx="25" ry="9.5" fill="{fill}" stroke="{line}" stroke-width="2"/>' + inner)


CAMERA = [
    # ---- rugs (slot covor) ----
    dict(id="covor_albastru", nume="Covor rotund albastru", slot="covor", pret={"banuti": 45},
         mesaj="Covorul albastru e în fața patului de consultații!",
         pic=rug("#bcd8f2", "#6f9fd0",
                 '<ellipse cx="0" cy="-8" rx="17" ry="6.2" fill="none" stroke="#ffffff" stroke-width="1.6" stroke-dasharray="2 3"/>'
                 '<g stroke="#ffffff" stroke-width="1.5" stroke-linecap="round"><path d="M-7,-8 L7,-8 M-4,-11 L4,-5 M4,-11 L-4,-5"/></g>')),
    dict(id="covor_curcubeu", nume="Covor curcubeu", slot="covor", pret={"banuti": 70},
         mesaj="Un curcubeu pe podeaua clinicii!",
         pic=('<ellipse cx="0" cy="-8" rx="26" ry="10" fill="#f08a96"/><ellipse cx="0" cy="-8" rx="21" ry="8" fill="#f6b26b"/>'
              '<ellipse cx="0" cy="-8" rx="16" ry="6" fill="#f6d86b"/><ellipse cx="0" cy="-8" rx="11" ry="4.2" fill="#8fd0a0"/>'
              '<ellipse cx="0" cy="-8" rx="6" ry="2.3" fill="#86a8ea"/>'
              '<ellipse cx="0" cy="-8" rx="26" ry="10" fill="none" stroke="#c45a78" stroke-width="1.5"/>')),
    dict(id="covor_frunze", nume="Covor cu frunze", slot="covor", pret={"banuti": 55},
         mesaj="Covorul cu frunze aduce grădina în clinică!",
         pic=rug("#cfe8d8", "#5a9a74",
                 ''.join(f'<ellipse cx="{x}" cy="{y}" rx="4.5" ry="1.8" fill="#6fb38a" transform="rotate({r} {x} {y})"/>'
                         for x, y, r in ((-14, -9, -20), (-6, -5, 15), (3, -11, -10), (12, -7, 20), (-2, -8, 40), (17, -10, -30))))),
    dict(id="covor_dungi", nume="Covor mare cu dungi", slot="covor", pret={"banuti": 80}, k=1.15,
         mesaj="Covorul cel mare acoperă tot colțul. Ce cald arată!",
         pic=('<path d="M-30,-8 L0,-20 L30,-8 L0,4 Z" fill="#f7efe3" stroke="#b8794e" stroke-width="1.8"/>'
              '<path d="M-22,-11.2 L8,0.8 M-14,-14.4 L16,-2.4 M-6,-17.6 L24,-5.6" stroke="#e07a7a" stroke-width="3"/>'
              '<path d="M-26,-9.6 L4,2.4 M-18,-12.8 L12,-0.8 M-10,-16 L20,-4" stroke="#8fc7b8" stroke-width="1.6"/>')),
    dict(id="blanita", nume="Blăniță albă", slot="covor", pret={"inimioare": 4},
         mesaj="Blănița albă e moale ca un nor. Muffy o adoră!",
         pic=('<path d="M-26,-8 q3,-6 7,-4 q2,-6 7,-4 q3,-5 7,-3 q3,-5 7,-2 q4,-4 7,-1 q5,-2 6,3 q4,2 1,6 q2,5 -4,5 q-2,4 -7,2 '
              'q-4,4 -8,1 q-4,3 -8,0 q-5,2 -7,-2 q-6,0 -5,-4 q-4,-3 -3,-6 Z" fill="#fbfbf8" stroke="#c9c4bb" stroke-width="1.5"/>'
              '<path d="M-14,-8 q4,2 8,0 M2,-10 q4,2 8,0 M-4,-4 q4,2 8,0" stroke="#e2ddd3" stroke-width="1.2" fill="none"/>')),
    # ---- seats (slot fotoliu) ----
    dict(id="puf", nume="Puf roz", slot="fotoliu", pret={"banuti": 90},
         mesaj="Pufulețul roz e în colț: perfect pentru o pauză!",
         pic=('<path d="M-22,0 C-26,-14 -18,-30 0,-31 C18,-30 26,-14 22,0 Z" fill="#f2b8c3" stroke="#c45a78" stroke-width="1.6"/>'
              '<path d="M-14,-12 C-6,-6 6,-6 14,-12" stroke="#d98a9c" stroke-width="1.6" fill="none"/>'
              '<ellipse cx="-8" cy="-22" rx="5" ry="3" fill="#ffffff" opacity="0.5"/>')),
    dict(id="fotoliu_galben", nume="Fotoliu galben", slot="fotoliu", pret={"banuti": 120},
         mesaj="Fotoliul galben luminează colțul clinicii!",
         pic=('<rect x="-18" y="-34" width="36" height="22" rx="8" fill="#f6d86b" stroke="#c99526" stroke-width="1.5"/>'
              '<rect x="-22" y="-20" width="44" height="14" rx="6" fill="#f9e39a" stroke="#c99526" stroke-width="1.5"/>'
              '<circle cx="-8" cy="-26" r="1.6" fill="#c99526"/><circle cx="8" cy="-26" r="1.6" fill="#c99526"/>'
              '<rect x="-20" y="-7" width="4" height="7" fill="#7a5236"/><rect x="16" y="-7" width="4" height="7" fill="#7a5236"/>')),
    dict(id="balansoar", nume="Balansoar", slot="fotoliu", pret={"banuti": 160},
         mesaj="Balansoarul se leagănă încet în colțul clinicii.",
         pic=('<path d="M-24,-2 Q0,6 24,-2" stroke="#8a5a36" stroke-width="3" fill="none"/>'
              '<path d="M-14,-2 L-12,-16 M12,-2 L12,-16" stroke="#8a5a36" stroke-width="3"/>'
              '<rect x="-16" y="-20" width="30" height="6" rx="2" fill="#b8794e"/>'
              '<path d="M-14,-20 L-16,-44 L10,-44 L12,-20" fill="#c99566" stroke="#8a5a36" stroke-width="1.8"/>'
              '<path d="M-8,-22 L-9,-42 M-1,-22 L-1,-42 M6,-22 L6,-42" stroke="#8a5a36" stroke-width="1.4"/>'
              '<rect x="-14" y="-24" width="26" height="6" rx="3" fill="#8fd0c0"/>')),
    # ---- on the desk (slot birou) ----
    dict(id="lampa_ciuperca", nume="Lampă ciupercă", slot="birou", pret={"banuti": 45},
         mesaj="Lampa ciupercă strălucește pe birou!",
         pic=('<circle cx="0" cy="-26" r="20" fill="#ffe7a6" opacity="0.35"/>'
              '<path d="M-5,0 L-4,-18 L4,-18 L5,0 Z" fill="#fff6e6" stroke="#b8a98f" stroke-width="1.4"/>'
              '<path d="M-17,-17 C-17,-34 17,-34 17,-17 Z" fill="#e0485a" stroke="#a8313f" stroke-width="1.6"/>'
              '<circle cx="-8" cy="-24" r="2.6" fill="#fff"/><circle cx="3" cy="-28" r="2.2" fill="#fff"/><circle cx="10" cy="-21" r="2" fill="#fff"/>')),
    dict(id="cana", nume="Cană cu cacao", slot="birou", pret={"banuti": 20},
         mesaj="O cană de cacao caldă te așteaptă pe birou!",
         pic=('<path d="M-9,-20 L9,-20 L8,0 L-8,0 Z" fill="#f2b8c3" stroke="#c45a78" stroke-width="1.6"/>'
              '<path d="M9,-15 q8,1 6,8 q-1,4 -7,4" stroke="#c45a78" stroke-width="2.2" fill="none"/>'
              '<ellipse cx="0" cy="-20" rx="9" ry="2.4" fill="#7a4a2e"/>' + heart(0, -10, 0.35, "#ffffff") +
              '<path d="M-3,-24 q-3,-5 0,-9 q3,-4 0,-8 M4,-24 q-3,-5 0,-9" stroke="#ffffff" stroke-width="1.6" fill="none" opacity="0.85"/>')),
    dict(id="lampa_luna", nume="Lampă lună", slot="birou", pret={"banuti": 65},
         mesaj="Luna de pe birou veghează clinica toată noaptea.",
         pic=('<circle cx="0" cy="-26" r="22" fill="#fff3c4" opacity="0.35"/>'
              '<rect x="-9" y="-3" width="18" height="3" rx="1.5" fill="#b8794e"/><rect x="-1.2" y="-10" width="2.4" height="8" fill="#b8794e"/>'
              '<circle cx="0" cy="-24" r="14" fill="#fff3c4" stroke="#e0c070" stroke-width="1.5"/>'
              '<circle cx="-5" cy="-27" r="2.6" fill="#efdc9e"/><circle cx="5" cy="-20" r="3.2" fill="#efdc9e"/><circle cx="4" cy="-30" r="1.6" fill="#efdc9e"/>')),
    # ---- on the left wall (slot tablou) ----
    dict(id="poster_muffy", nume="Portretul lui Muffy", slot="tablou", pret={"inimioare": 3},
         mesaj="Portretul lui Muffy e pe perete. Ce model frumos!",
         pic=('<rect x="-17" y="-42" width="34" height="40" rx="2" fill="#f6c859" stroke="#c99526" stroke-width="2"/>'
              '<rect x="-12" y="-37" width="24" height="30" fill="#f6dfe4"/>'
              '<path d="M-9,-14 L-10,-30 L-3,-24 L3,-24 L10,-30 L9,-14 C9,-9 -9,-9 -9,-14 Z" fill="#8f909b" stroke="#5f5f6b" stroke-width="1"/>'
              '<ellipse cx="-4" cy="-19" rx="2.4" ry="2.8" fill="#9fb444"/><ellipse cx="4" cy="-19" rx="2.4" ry="2.8" fill="#9fb444"/>'
              '<path d="M-1.5,-15 L1.5,-15 L0,-13.5 Z" fill="#ee9fac"/>')),
    dict(id="oglinda", nume="Oglindă rotundă", slot="tablou", pret={"banuti": 70},
         mesaj="Oglinda rotundă e pe perete: zâmbește, Dr. Maria!",
         pic=('<circle cx="0" cy="-22" r="19" fill="#e3c08f" stroke="#b8794e" stroke-width="2"/>'
              '<circle cx="0" cy="-22" r="14" fill="#dcefff"/>'
              '<path d="M-9,-26 L-3,-32 M-6,-20 L4,-30" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round"/>')),
    dict(id="diploma", nume="Diploma Dr. Maria", slot="tablou", pret={"inimioare": 5},
         mesaj="Diploma ta e pe perete. Toți pacienții o văd!",
         pic=('<rect x="-20" y="-40" width="40" height="32" rx="2" fill="#2f4858" stroke="#1d2f3b" stroke-width="2"/>'
              '<rect x="-16" y="-36" width="32" height="24" fill="#fffaf0"/>'
              '<text x="0" y="-27" text-anchor="middle" font-size="5.5" font-weight="900" fill="#b8405e">DIPLOMĂ</text>'
              '<text x="0" y="-20" text-anchor="middle" font-size="5" font-weight="800" fill="#4a7f74">Dr. Maria</text>'
              '<circle cx="10" cy="-15" r="4" fill="#e0485a"/><path d="M8,-12 L7,-7 L10,-9 L13,-7 L12,-12" fill="#e0485a"/>')),
    dict(id="tablou_flori", nume="Tablou cu lalele", slot="tablou", pret={"banuti": 85},
         mesaj="Lalelele din tablou nu trebuie udate niciodată!",
         pic=('<rect x="-17" y="-44" width="34" height="42" rx="2" fill="#ffffff" stroke="#8fc7b8" stroke-width="2.4"/>'
              '<rect x="-12" y="-39" width="24" height="32" fill="#fff3e6"/>'
              '<path d="M-6,-10 L6,-10 L5,-16 L-5,-16 Z" fill="#86a8ea"/>'
              '<path d="M-3,-16 L-6,-28 M0,-16 L0,-31 M3,-16 L6,-27" stroke="#5a9a5b" stroke-width="1.4"/>'
              '<path d="M-9,-28 q3,-6 6,0 q-3,3 -6,0 Z" fill="#e0485a"/><path d="M-3,-31 q3,-6 6,0 q-3,3 -6,0 Z" fill="#f59ab5"/>'
              '<path d="M3,-27 q3,-6 6,0 q-3,3 -6,0 Z" fill="#f6c445"/>')),
    # ---- on the window sill (slot pervaz) ----
    dict(id="lumanare", nume="Lumânare de Crăciun", slot="pervaz", pret={"banuti": 20},
         mesaj="Lumânarea pâlpâie pe pervaz.",
         pic=('<circle cx="0" cy="-32" r="12" fill="#ffe7a6" opacity="0.4"/>'
              '<ellipse cx="0" cy="-2" rx="14" ry="3" fill="#3f8a5c"/>'
              '<circle cx="-9" cy="-3" r="2.2" fill="#e0485a"/><circle cx="9" cy="-3" r="2.2" fill="#e0485a"/>'
              '<rect x="-5" y="-26" width="10" height="23" rx="2" fill="#e0485a" stroke="#a8313f" stroke-width="1.4"/>'
              '<path d="M0,-27 L0,-30" stroke="#3d3550" stroke-width="1.2"/>'
              '<path d="M0,-38 C-4,-33 -3,-29 0,-29 C3,-29 4,-33 0,-38 Z" fill="#f6b24a"/>')),
    dict(id="cactus", nume="Cactus mic", slot="pervaz", pret={"banuti": 25},
         mesaj="Cactusul stă cuminte pe pervaz. Nu-l mângâia!",
         pic=('<path d="M-9,-12 L9,-12 L7,0 L-7,0 Z" fill="#f6efe6" stroke="#b8a98f" stroke-width="1.4"/>'
              '<rect x="-6" y="-34" width="12" height="23" rx="6" fill="#6fb38a" stroke="#3f8a5c" stroke-width="1.4"/>'
              '<path d="M6,-22 q6,0 6,-6 l0,-4" stroke="#3f8a5c" stroke-width="5" stroke-linecap="round" fill="none"/>'
              '<path d="M6,-22 q6,0 6,-6 l0,-4" stroke="#6fb38a" stroke-width="3" stroke-linecap="round" fill="none"/>'
              '<circle cx="0" cy="-36" r="3.4" fill="#f59ab5"/>')),
    dict(id="ursulet", nume="Ursuleț", slot="pervaz", pret={"banuti": 50},
         mesaj="Ursulețul s-a așezat pe pervaz și se uită la zăpadă.",
         pic=('<circle cx="-8" cy="-30" r="4" fill="#c99566" stroke="#8a5a36" stroke-width="1.2"/><circle cx="8" cy="-30" r="4" fill="#c99566" stroke="#8a5a36" stroke-width="1.2"/>'
              '<ellipse cx="0" cy="-9" rx="11" ry="10" fill="#c99566" stroke="#8a5a36" stroke-width="1.4"/>'
              '<circle cx="0" cy="-24" r="9" fill="#c99566" stroke="#8a5a36" stroke-width="1.4"/>'
              '<ellipse cx="0" cy="-21" rx="4" ry="3" fill="#efd3a8"/><circle cx="0" cy="-22" r="1.3" fill="#3d3550"/>'
              '<circle cx="-3.5" cy="-26" r="1.2" fill="#3d3550"/><circle cx="3.5" cy="-26" r="1.2" fill="#3d3550"/>'
              '<path d="M-6,-16 L0,-13 L6,-16 L4,-12 L0,-13 L-4,-12 Z" fill="#e0485a"/>')),
    # ---- on the floor, front right (slot colt) ----
    dict(id="om_zapada", nume="Om de zăpadă de pluș", slot="colt", pret={"banuti": 75},
         mesaj="Omul de zăpadă de pluș păzește colțul clinicii!",
         pic=('<circle cx="0" cy="-11" r="11" fill="#fbfbf8" stroke="#b9c4d8" stroke-width="1.5"/>'
              '<circle cx="0" cy="-29" r="8" fill="#fbfbf8" stroke="#b9c4d8" stroke-width="1.5"/>'
              '<rect x="-7" y="-39" width="14" height="3" rx="1" fill="#3d3550"/><rect x="-4.5" y="-46" width="9" height="8" fill="#3d3550"/>'
              '<circle cx="-3" cy="-31" r="1.2" fill="#3d3550"/><circle cx="3" cy="-31" r="1.2" fill="#3d3550"/>'
              '<path d="M0,-28 L6,-27 L0,-26 Z" fill="#f6a04a"/>'
              '<path d="M-8,-21 q8,4 16,0 l0,3 q-8,4 -16,0 Z" fill="#8fd0c0"/><path d="M5,-20 l2,8" stroke="#8fd0c0" stroke-width="3"/>'
              '<circle cx="0" cy="-14" r="1.3" fill="#3d3550"/><circle cx="0" cy="-8" r="1.3" fill="#3d3550"/>')),
    dict(id="lampadar", nume="Lampadar", slot="colt", pret={"banuti": 110},
         mesaj="Lampadarul aruncă o lumină caldă în colțul clinicii.",
         pic=('<circle cx="0" cy="-44" r="16" fill="#ffe7a6" opacity="0.35"/>'
              '<ellipse cx="0" cy="-1.5" rx="9" ry="2.5" fill="#8a93a0"/><rect x="-1.4" y="-40" width="2.8" height="39" fill="#8a93a0"/>'
              '<path d="M-11,-40 L11,-40 L7,-53 L-7,-53 Z" fill="#fff6e6" stroke="#d9b35a" stroke-width="1.4"/>')),
]

# Muffy's own things that stay in the room (shelf "Muffy", placed on the floor)
MUFFY_CAMERA = [
    dict(id="pernuta_nor", nume="Pernuță nor", slot="perna", pret={"banuti": 40},
         mesaj="Pernuța nor e lângă Muffy. Somn ușor!",
         pic=('<path d="M-22,0 q-6,-10 4,-14 q2,-10 12,-8 q6,-8 14,0 q10,-2 10,8 q8,6 0,14 Z" fill="#dcefff" stroke="#6f9fd0" stroke-width="1.6"/>'
              '<circle cx="-6" cy="-8" r="1.3" fill="#3d3550"/><circle cx="6" cy="-8" r="1.3" fill="#3d3550"/>'
              '<path d="M-3,-5 q3,2 6,0" stroke="#3d3550" stroke-width="1.2" fill="none"/>'
              '<ellipse cx="-10" cy="-5" rx="2.6" ry="1.4" fill="#f2a3b2"/><ellipse cx="10" cy="-5" rx="2.6" ry="1.4" fill="#f2a3b2"/>')),
    dict(id="soricel", nume="Șoricel de jucărie", slot="jucarie", pret={"banuti": 20},
         mesaj="Muffy are un șoricel nou de vânat!",
         pic=('<path d="M14,-4 q10,-2 14,-10" stroke="#ee9fac" stroke-width="1.6" fill="none"/>'
              '<path d="M-16,-2 C-14,-14 6,-16 15,-3 Z" fill="#b5b6c0" stroke="#6b6c77" stroke-width="1.4"/>'
              '<circle cx="-7" cy="-12" r="4.5" fill="#b5b6c0" stroke="#6b6c77" stroke-width="1.2"/><circle cx="-7" cy="-12" r="2.4" fill="#f2b3bd"/>'
              '<circle cx="-12" cy="-6" r="1.1" fill="#3d3550"/><circle cx="-17" cy="-3" r="1.4" fill="#ee9fac"/>')),
    dict(id="minge", nume="Minge cu clopoțel", slot="jucarie", pret={"banuti": 15},
         mesaj="Mingea cu clopoțel sună când Muffy o împinge!",
         pic=('<circle cx="0" cy="-12" r="12" fill="#f59ab5" stroke="#c45a78" stroke-width="1.5"/>'
              '<path d="M-12,-12 h24 M0,-24 v24" stroke="#ffffff" stroke-width="2.2"/>'
              '<circle cx="0" cy="-12" r="3.4" fill="#f6c859" stroke="#c99526" stroke-width="1"/>')),
]

def perle(n=17):
    """Pearls along the curve of the neck: a quadratic Bézier from (282,552) to (498,552)."""
    pts = []
    for i in range(n):
        t = i / (n - 1)
        x = (1 - t) ** 2 * 282 + 2 * (1 - t) * t * 390 + t ** 2 * 498
        y = (1 - t) ** 2 * 552 + 2 * (1 - t) * t * 640 + t ** 2 * 552
        pts.append((x, y))
    return pts


# ======================================================================================
# MUFFY — accessories, in muffy.svg coordinates
# ======================================================================================
MUFFY = [
    # ---- head (slot cap) — the crown "coronita" is here too ----
    dict(id="caciula_mos", nume="Căciulă de Moș Crăciun", slot="cap", pret={"banuti": 45}, icon=(390, 220, 0.24),
         mesaj="Ho-ho-ho! Muffy e gata de Crăciun!",
         fata=('<path d="M300,312 C306,236 352,196 412,192 C470,190 512,170 540,206 C516,200 480,214 470,240 C478,262 482,288 482,312 Z" '
               f'fill="#e0485a" stroke="#a8313f" stroke-width="6" {OUT}/>'
               '<path d="M326,250 C356,222 402,212 440,216" stroke="#f27080" stroke-width="10" fill="none" opacity="0.6" stroke-linecap="round"/>'
               '<rect x="286" y="296" width="210" height="40" rx="20" fill="#fbfbf8" stroke="#c9c4bb" stroke-width="5"/>'
               '<circle cx="544" cy="214" r="22" fill="#fbfbf8" stroke="#c9c4bb" stroke-width="5"/>')),
    dict(id="coarne_ren", nume="Coarne de ren", slot="cap", pret={"banuti": 50}, icon=(390, 230, 0.2),
         mesaj="Muffy e cel mai drăguț ren din clinică!",
         fata=(''.join(f'<path d="{d}" stroke="#8a5a36" stroke-width="16" fill="none" {OUT}/><path d="{d}" stroke="#b8794e" stroke-width="9" fill="none" {OUT}/>'
                       for d in ("M330,300 C318,250 312,214 300,176 M318,240 L276,214 M308,204 L328,168",
                                 "M450,300 C462,250 468,214 480,176 M462,240 L504,214 M472,204 L452,168"))
               + '<path d="M296,320 C330,286 450,286 484,320" stroke="#e0485a" stroke-width="14" fill="none" stroke-linecap="round"/>'
               + '<circle cx="300" cy="318" r="9" fill="#f6c859"/><circle cx="480" cy="318" r="9" fill="#f6c859"/>')),
    dict(id="coronita_flori", nume="Coroniță de flori", slot="cap", pret={"banuti": 55}, icon=(390, 300, 0.22),
         mesaj="Muffy poartă o coroniță de flori de primăvară!",
         fata=('<path d="M268,326 C320,282 460,282 512,326" stroke="#5a9a5b" stroke-width="8" fill="none" stroke-linecap="round"/>'
               + ''.join(f'<g transform="translate({x},{y})">' + ''.join(
                   f'<circle cx="{dx}" cy="{dy}" r="11" fill="{c}"/>' for dx, dy in ((0, -11), (10, -3), (6, 9), (-6, 9), (-10, -3)))
                         + f'<circle r="7" fill="#f6c859"/></g>'
                         for x, y, c in ((282, 316, "#f59ab5"), (330, 296, "#ffffff"), (390, 288, "#f08a96"), (450, 296, "#ffffff"), (498, 316, "#9b82d6")))
               + ''.join(f'<ellipse cx="{x}" cy="{y}" rx="12" ry="6" fill="#6fb38a" transform="rotate({r} {x} {y})"/>'
                         for x, y, r in ((306, 312, -30), (360, 296, -10), (420, 296, 10), (474, 312, 30))))),
    dict(id="bereta", nume="Beretă roșie", slot="cap", pret={"banuti": 40}, icon=(400, 270, 0.26),
         mesaj="Muffy poartă bereta ca o pictoriță din Paris!",
         fata=('<ellipse cx="404" cy="282" rx="128" ry="46" fill="#c8384a" stroke="#8f2433" stroke-width="6" transform="rotate(-8 404 282)"/>'
               '<path d="M300,300 C340,318 440,316 500,290" stroke="#8f2433" stroke-width="6" fill="none"/>'
               '<path d="M404,236 l4,-18" stroke="#8f2433" stroke-width="8" stroke-linecap="round"/>'
               '<ellipse cx="370" cy="262" rx="40" ry="12" fill="#e05a6a" opacity="0.6" transform="rotate(-8 370 262)"/>')),
    dict(id="tiara", nume="Tiară cu steluță", slot="cap", pret={"inimioare": 5}, icon=(390, 262, 0.24),
         mesaj="Muffy strălucește ca o prințesă!",
         fata=('<path d="M300,306 C340,278 440,278 480,306" stroke="#d9dde6" stroke-width="10" fill="none" stroke-linecap="round"/>'
               '<path d="M330,292 L346,262 L366,284 L390,236 L414,284 L434,262 L450,292" fill="#eef2f8" stroke="#9aa3b5" stroke-width="5" stroke-linejoin="round"/>'
               + star(390, 236, 22, "#f6c859", "#c99526", 4)
               + '<circle cx="346" cy="262" r="7" fill="#86c8f0"/><circle cx="434" cy="262" r="7" fill="#86c8f0"/>'
               '<circle cx="390" cy="284" r="8" fill="#f59ab5"/>')),
    dict(id="oglinda_frontala", nume="Oglindă frontală de doctor", slot="cap", pret={"banuti": 60}, icon=(390, 300, 0.24),
         mesaj="Cu oglinda frontală, Muffy e o asistentă adevărată!",
         fata=('<path d="M262,350 C290,300 490,300 518,350" stroke="#3d3550" stroke-width="12" fill="none" stroke-linecap="round"/>'
               '<circle cx="390" cy="306" r="40" fill="#c9ced6" stroke="#6b6c77" stroke-width="6"/>'
               '<circle cx="390" cy="306" r="28" fill="#eef6ff"/><circle cx="390" cy="306" r="7" fill="#3d3550"/>'
               '<path d="M372,292 l10,-10" stroke="#ffffff" stroke-width="6" stroke-linecap="round"/>')),
    dict(id="joben", nume="Joben mic", slot="cap", pret={"banuti": 65}, icon=(410, 230, 0.24),
         mesaj="Muffy și-a pus jobenul. Foarte elegantă!",
         fata=('<g transform="rotate(10 410 290)"><ellipse cx="410" cy="290" rx="78" ry="16" fill="#2f4858" stroke="#1d2f3b" stroke-width="5"/>'
               '<path d="M362,288 L368,186 L452,186 L458,288 Z" fill="#2f4858" stroke="#1d2f3b" stroke-width="5"/>'
               '<rect x="364" y="252" width="92" height="18" fill="#e0485a"/>'
               '<ellipse cx="410" cy="186" rx="42" ry="10" fill="#3c5a6c" stroke="#1d2f3b" stroke-width="5"/>'
               '<circle cx="444" cy="258" r="9" fill="#3f8a5c"/><circle cx="452" cy="268" r="6" fill="#e0485a"/></g>')),
    # ---- eyes (slot ochi) ----
    dict(id="ochelari_soare", nume="Ochelari de soare cu inimioare", slot="ochi", pret={"banuti": 35}, icon=(390, 420, 0.2),
         mesaj="Muffy e o vedetă cu ochelarii de soare!",
         fata=('<path d="M262,400 L222,384 M518,400 L558,384" stroke="#c45a78" stroke-width="7" stroke-linecap="round"/>'
               + heart(322, 424, 4.6, "#e0607a", 'stroke="#a83a55" stroke-width="1.3"')
               + heart(458, 424, 4.6, "#e0607a", 'stroke="#a83a55" stroke-width="1.3"')
               + '<path d="M366,404 Q390,392 414,404" stroke="#a83a55" stroke-width="7" fill="none"/>'
               '<ellipse cx="300" cy="404" rx="12" ry="7" fill="#ffffff" opacity="0.55"/><ellipse cx="436" cy="404" rx="12" ry="7" fill="#ffffff" opacity="0.55"/>')),
    dict(id="ochelari_rotunzi", nume="Ochelari rotunzi", slot="ochi", pret={"banuti": 30}, icon=(390, 418, 0.2),
         mesaj="Cu ochelarii rotunzi, Muffy pare foarte deșteaptă!",
         fata=('<g fill="#ffffff" fill-opacity="0.18" stroke="#8a5a36" stroke-width="7">'
               '<circle cx="322" cy="418" r="50"/><circle cx="458" cy="418" r="50"/></g>'
               '<path d="M372,412 Q390,398 408,412 M272,410 L226,396 M508,410 L554,396" stroke="#8a5a36" stroke-width="7" fill="none" stroke-linecap="round"/>')),
    dict(id="ochelari_stea", nume="Ochelari steluță", slot="ochi", pret={"banuti": 45}, icon=(390, 418, 0.2),
         mesaj="Steluțe pe ochi: Muffy e gata de petrecere!",
         fata=(star(322, 420, 58, "#f6c859", "#c99526", 6) + star(458, 420, 58, "#f6c859", "#c99526", 6)
               + '<circle cx="322" cy="424" r="26" fill="#9fd8f0" opacity="0.85"/><circle cx="458" cy="424" r="26" fill="#9fd8f0" opacity="0.85"/>'
               '<path d="M374,412 Q390,402 406,412" stroke="#c99526" stroke-width="7" fill="none"/>')),
    # ---- neck (slot gat) ----
    dict(id="papion", nume="Papion roșu", slot="gat", pret={"banuti": 25}, icon=(390, 578, 0.3),
         mesaj="Muffy poartă papion. Arată ca la o gală!",
         fata=('<path d="M390,578 L330,546 L330,610 Z" fill="#e0485a" stroke="#a8313f" stroke-width="6" stroke-linejoin="round"/>'
               '<path d="M390,578 L450,546 L450,610 Z" fill="#e0485a" stroke="#a8313f" stroke-width="6" stroke-linejoin="round"/>'
               '<rect x="374" y="562" width="32" height="32" rx="8" fill="#f06070" stroke="#a8313f" stroke-width="6"/>'
               '<circle cx="346" cy="566" r="5" fill="#ffffff"/><circle cx="346" cy="592" r="5" fill="#ffffff"/><circle cx="434" cy="566" r="5" fill="#ffffff"/><circle cx="434" cy="592" r="5" fill="#ffffff"/>')),
    dict(id="fular", nume="Fular de iarnă", slot="gat", pret={"banuti": 40}, icon=(390, 610, 0.24),
         mesaj="Muffy și-a pus fularul. Nu-i mai e frig!",
         fata=('<path d="M276,548 C320,590 460,590 504,548 L512,584 C466,628 314,628 268,584 Z" fill="#e0485a" stroke="#a8313f" stroke-width="6" stroke-linejoin="round"/>'
               '<path d="M318,580 l-6,34 M360,592 l-2,34 M420,592 l2,34 M462,580 l6,34" stroke="#ffffff" stroke-width="10"/>'
               '<path d="M330,596 L310,700 L356,706 L366,606 Z" fill="#e0485a" stroke="#a8313f" stroke-width="6" stroke-linejoin="round"/>'
               '<path d="M318,650 l40,4 M314,676 l40,4" stroke="#ffffff" stroke-width="10"/>'
               '<path d="M310,700 l-4,16 M322,702 l-2,16 M334,703 l0,16 M346,704 l1,16" stroke="#a8313f" stroke-width="5" stroke-linecap="round"/>')),
    dict(id="bandana", nume="Bandană mentă", slot="gat", pret={"banuti": 30}, icon=(390, 600, 0.24),
         mesaj="Bandana mentă se potrivește cu clinica!",
         fata=('<path d="M278,552 C330,586 450,586 502,552 L390,676 Z" fill="#8fd0c0" stroke="#3f7f70" stroke-width="6" stroke-linejoin="round"/>'
               + ''.join(f'<circle cx="{x}" cy="{y}" r="6" fill="#ffffff"/>' for x, y in ((340, 590), (390, 600), (440, 590), (366, 626), (414, 626), (390, 652)))
               + '<path d="M278,552 l-22,-12 M278,552 l-18,10" stroke="#3f7f70" stroke-width="8" stroke-linecap="round"/>')),
    dict(id="zgarda", nume="Zgardă cu clopoțel", slot="gat", pret={"banuti": 35}, icon=(390, 590, 0.3),
         mesaj="Cling-cling! Acum o auzi pe Muffy de departe.",
         fata=('<path d="M284,556 C330,588 450,588 496,556" stroke="#5f3f9a" stroke-width="22" fill="none" stroke-linecap="round"/>'
               '<path d="M284,556 C330,588 450,588 496,556" stroke="#7d5cc8" stroke-width="14" fill="none" stroke-linecap="round"/>'
               '<circle cx="390" cy="606" r="22" fill="#f6c859" stroke="#c99526" stroke-width="5"/>'
               '<path d="M372,606 h36" stroke="#c99526" stroke-width="4"/><circle cx="390" cy="616" r="4" fill="#8a6a1a"/>'
               '<circle cx="382" cy="598" r="5" fill="#fff3c4"/>')),
    dict(id="colier", nume="Colier de perle", slot="gat", pret={"inimioare": 4}, icon=(390, 590, 0.28),
         mesaj="Perlele îi stau minunat lui Muffy!",
         fata=(''.join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="10" fill="#fbf6ee" stroke="#c9bfae" stroke-width="3"/>'
                       for x, y in perle())
               + '<circle cx="390" cy="618" r="16" fill="#f59ab5" stroke="#c45a78" stroke-width="4"/>')),
    dict(id="medalie", nume="Medalia celei mai bune asistente", slot="gat", pret={"inimioare": 6}, icon=(390, 620, 0.26),
         mesaj="Muffy a primit medalia celei mai bune asistente!",
         fata=('<path d="M320,556 L374,640 M460,556 L406,640" stroke="#e0485a" stroke-width="22" stroke-linecap="round"/>'
               '<path d="M320,556 L374,640 M460,556 L406,640" stroke="#4a7fd8" stroke-width="8" stroke-linecap="round"/>'
               '<circle cx="390" cy="664" r="38" fill="#f6c859" stroke="#c99526" stroke-width="6"/>'
               '<circle cx="390" cy="664" r="26" fill="none" stroke="#e9b53f" stroke-width="4"/>'
               + heart(390, 664, 1.5, "#e0485a"))),
    # ---- ear (slot ureche) — the bow "fundita" is here too ----
    dict(id="floare_ureche", nume="Floare la ureche", slot="ureche", pret={"banuti": 25}, icon=(296, 262, 0.34),
         mesaj="Muffy are o floare la ureche, ca în vacanță!",
         fata=('<g transform="translate(296,262) rotate(-20)">'
               + ''.join(f'<ellipse cx="0" cy="-26" rx="18" ry="28" fill="#f2678a" stroke="#c4405e" stroke-width="4" transform="rotate({a})"/>' for a in (0, 72, 144, 216, 288))
               + '<circle r="12" fill="#f6c859"/><path d="M0,0 l8,-22" stroke="#f6c859" stroke-width="4"/></g>')),
    dict(id="agrafa", nume="Agrafă steluță", slot="ureche", pret={"banuti": 20}, icon=(300, 270, 0.36),
         mesaj="Agrafa steluță sclipește pe urechea lui Muffy!",
         fata=('<rect x="262" y="290" width="70" height="12" rx="6" fill="#d9dde6" stroke="#9aa3b5" stroke-width="3" transform="rotate(-36 297 296)"/>'
               + star(300, 268, 34, "#f6c859", "#c99526", 5) + '<circle cx="292" cy="260" r="6" fill="#fff3c4"/>')),
    # ---- back (slot spate) — the cape "pelerina" is here too ----
    dict(id="aripi_inger", nume="Aripioare de înger", slot="spate", pret={"inimioare": 6}, icon=(390, 690, 0.16),
         mesaj="Muffy are aripioare de înger. Ce dulce!",
         spate=(''.join(f'<g transform="translate(390,690) scale({sx * 0.82},0.82) rotate(-6)">'
                        '<path d="M40,0 C120,-120 260,-150 300,-80 C270,-60 290,-20 250,0 C240,30 200,40 160,30 C130,60 80,50 40,20 Z" '
                        'fill="#fbfbf8" stroke="#c9c4bb" stroke-width="6" stroke-linejoin="round"/>'
                        '<path d="M80,-10 C130,-60 200,-90 260,-80 M90,10 C140,-20 190,-30 240,-14 M100,26 C140,10 170,12 200,20" stroke="#dcd6cb" stroke-width="5" fill="none"/></g>'
                        for sx in (1, -1)))),
    dict(id="aripi_fluture", nume="Aripi de fluture", slot="spate", pret={"banuti": 90}, icon=(390, 690, 0.16),
         mesaj="Muffy zboară ca un fluture prin clinică!",
         spate=(''.join(f'<g transform="translate(390,690) scale({sx * 0.82},0.82) rotate(-6)">'
                        '<path d="M30,-10 C90,-190 300,-200 290,-90 C282,-30 180,-10 30,0 Z" fill="#9b82d6" stroke="#5f3f9a" stroke-width="6" stroke-linejoin="round"/>'
                        '<path d="M30,10 C150,10 250,40 230,110 C200,170 90,120 30,20 Z" fill="#f59ab5" stroke="#c45a78" stroke-width="6" stroke-linejoin="round"/>'
                        '<circle cx="200" cy="-100" r="30" fill="#f6c859" opacity="0.85"/><circle cx="150" cy="70" r="20" fill="#ffffff" opacity="0.7"/></g>'
                        for sx in (1, -1)))),
]

# The order things show up on the shelves: 4 at a time per row; a bought one is replaced
# by the next unbought one the next time Maria walks into the shop.
ORDINE = {
    "Muffy": ["fundita", "perna", "jucarie", "pelerina", "papion", "caciula_mos", "ochelari_soare", "soricel",
              "fular", "coarne_ren", "floare_ureche", "pernuta_nor", "ochelari_rotunzi", "bereta", "bandana", "minge",
              "coronita_flori", "agrafa", "zgarda", "oglinda_frontala", "ochelari_stea", "joben", "aripi_fluture"],
    "Camera": ["lampa", "covor", "tablou", "fotoliu", "covor_albastru", "lumanare", "puf", "cana",
               "oglinda", "cactus", "lampa_ciuperca", "covor_curcubeu", "om_zapada", "ursulet", "tablou_flori",
               "fotoliu_galben", "covor_frunze", "lampa_luna", "lampadar", "covor_dungi", "balansoar"],
    "Vitrina": ["scrisoare", "glob", "coronita", "tiara", "blanita", "poster_muffy", "colier", "diploma",
                "medalie", "aripi_inger"],
}

# slots of the first 11 things (made earlier in garden_shop.item_pic)
SLOT_VECHI = {"lampa": "birou", "covor": "covor", "tablou": "tablou", "fotoliu": "fotoliu", "glob": "pervaz",
              "perna": "perna", "jucarie": "jucarie", "fundita": "ureche", "coronita": "cap", "pelerina": "spate",
              "scrisoare": None}


def icon_din(m):
    """Shelf picture of a Muffy accessory = its own drawing, shrunk and centred on the shelf."""
    cx, cy, k = m["icon"]
    desen = m.get("spate", "") + m.get("fata", "")
    return f'<g transform="translate(0,-17) scale({k}) translate({-cx},{-cy})">{desen}</g>'
