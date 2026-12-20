"""Turns the concept art (concept/*.svg) into game sprites in assets/.

Run from the repo root:  python tools/make_assets.py

A "sprite" is one picture the game moves around on its own (Muffy, Maria).
The room is the "background layer"; the sleeping Muffy is cut out of it into
its own layer with the SAME size, so the two stack perfectly on top of each
other and the game can fade one in or out.
"""
import re, subprocess, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
CON, OUT = ROOT / "concept", ROOT / "assets"
OUT.mkdir(exist_ok=True)

# ---------- room: background layer + sleeping-Muffy layer ----------
tmp = OUT / "_room_tmp.svg"
subprocess.run([sys.executable, str(CON / "tools" / "room.py"), str(tmp)], check=True)
room = tmp.read_text(encoding="utf-8")
tmp.unlink()

# the sleeping Muffy is the <g transform="translate(..)"> group that holds the "z" letters
m = re.search(r'<g transform="translate\([^)]*\)">\n  <ellipse cx="0" cy="0" rx="40".*?</g>', room, re.S)
assert m, "sleeping Muffy not found in room.py output"
sleep_g = m.group(0)
room = room.replace(sleep_g, "")
room = re.sub(r'<rect width="1200" height="1120" fill="url\(#bg\)"/>\n', "", room)   # the page draws the night sky
room = re.sub(r'<rect width="1200" height="1120" fill="url\(#warm\)"/>\n', "", room)  # its edges show when cropped
room = re.sub(r'<text[^>]*>Concept:[^<]*</text>\n?', "", room)                       # caption

# give each fairy-light glow a class, so the game can make them twinkle with CSS
k = iter(range(10_000))
room = re.sub(r'<circle ([^>]*r="11"[^>]*filter="url\(#blur2\)")/>',
              lambda m: f'<circle class="bec b{next(k) % 3}" {m.group(1)}/>', room)
# crop to the room itself (the stars above it are drawn by the page)
room = room.replace('viewBox="0 0 1200 1120" width="1200" height="1120"', 'viewBox="0 140 1200 945"', 1)
head = room.split("\n", 1)[0]
(OUT / "camera.svg").write_text(room, encoding="utf-8")
(OUT / "muffy_doarme.svg").write_text(f'{head}\n{sleep_g}\n</svg>\n', encoding="utf-8")

# ---------- characters: drop backdrop, snow and the side panel, crop ----------
def sprite(src, dst, viewbox):
    s = (CON / src).read_text(encoding="utf-8")
    s = re.sub(r'\s*<rect width="1000" height="960" fill="url\(#bg\)"/>', "", s)
    s = re.sub(r'\s*<!-- sage backdrop[^>]*-->', "", s)
    s = re.sub(r'\s*<circle cx="390" cy="520" r="350"[^>]*/>', "", s)
    s = re.sub(r'\s*<g fill="#ffffff" opacity="0.9">.*?</g>', "", s, count=1, flags=re.S)
    s = re.sub(r'\s*<!-- ===== side panel.*?(?=</svg>)', "\n", s, flags=re.S)
    s = re.sub(r'viewBox="[^"]*" width="\d+" height="\d+"', f'viewBox="{viewbox}"', s, count=1)
    (OUT / dst).write_text(s, encoding="utf-8")

sprite("muffy.svg", "muffy.svg", "150 130 520 780")
sprite("maria.svg", "maria.svg", "170 120 440 800")
print("assets ok:", sorted(p.name for p in OUT.glob("*.svg")))
