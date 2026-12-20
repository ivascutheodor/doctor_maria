# -*- coding: utf-8 -*-
"""Verifică toate fișierele de probleme (*.json) din acest folder.

Rulare:  python verifica.py
Afișează, pe capitol: numărul de cazuri, distribuția literelor corecte, a formatelor,
a tipurilor și a dificultăților, plus orice eroare găsită. Codul de ieșire e 1 dacă există erori.
"""
import collections, glob, json, os, re, sys, unicodedata

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

AICI = os.path.dirname(os.path.abspath(__file__))
LITERE = list("ABCDE")
UNELTE = {"stetoscop", "termometru", "intrebare", "lupa", "analize", "microscop", "laborator"}
FORMATE = {"consultatie_rapida": (1, 1), "alege_investigatia": (0, 0), "dosarul_pacientului": (0, 0),
           "intrebarea_pacientului": (0, 1), "muffy_a_gresit": (0, 1), "pune_in_ordine": (0, 1),
           "laboratorul": (0, 2)}
MINIM = {"bio_02_sistemul_nervos": 60, "bio_03_analizatorii": 60}
MINIM_BIO, MINIM_CHIM = 40, 35
MARIME_PACHET = 10
MAX_TERMOMETRU = 1  # pe capitol, ca investigație greșită
# Cheia complementului grupat, ca în caietele UMF „Carol Davila”: litera -> afirmațiile corecte
TIPAR_GRUPAT = {"A": [[1, 2, 3]], "B": [[1, 3]], "C": [[2, 4]], "D": [[4]], "E": [[1, 2, 3, 4], []]}
TIPURI = ("simplu", "grupat", "calcul")
# Biologie (Theo, 20.12.2026): fiecare caz pornește de la o problemă reală, Maria caută singură
# 1-2 indicii, nimic nu se dă de la început, iar niciun indiciu nu conține răspunsul.
# capitolele de biologie rescrise deja după regulile noi (în curs: restul urmează)
CAPITOLE_NOI = {"bio_06_digestia_si_absorbtia", "bio_04_glandele_endocrine", "bio_05_miscarea", "bio_01_alcatuirea_corpului_uman", "bio_03_analizatorii"}
FORMATE_BIO = {k: (0, 0) if k == "alege_investigatia" else (1, 2) for k in FORMATE}
PRAG_SCURGERE = 0.5   # cât din cuvintele răspunsului corect poate apărea într-un indiciu
CUVINTE_GOALE = set("si sau de la in cu pe din un una o e este sunt ca care nu se al ale a lui ei "
                    "mai pentru prin dupa sa ce cel cea cele cei lor fi are au fost doar ii il le "
                    "spre iar fara mult multe foarte ori".split())


def cuvinte(text):
    """Rădăcinile (primele 6 litere, fără diacritice) ale cuvintelor cu sens."""
    t = unicodedata.normalize("NFD", text.lower())
    t = "".join(ch for ch in t if unicodedata.category(ch) != "Mn")
    return [w[:6] for w in re.findall(r"[a-z0-9]+", t) if len(w) > 2 and w not in CUVINTE_GOALE]


def scurgeri(p):
    """Indiciile care repetă cuvintele răspunsului corect (Maria ar putea doar potrivi cuvinte)."""
    if p["tip"] == "grupat":
        raspunsuri = [p["afirmatii"][str(k)] for k in p.get("afirmatii_corecte") or []]
    else:
        raspunsuri = [p["variante"][L] for L in p["corecte"]]
    indicii = list(p["indicii"]) + [x for x in p.get("investigatii") or [] if x.get("util")]
    if p["tip"] == "grupat":
        gresite = [v for k, v in p["afirmatii"].items() if int(k) not in (p.get("afirmatii_corecte") or [])]
    else:
        gresite = [v for L, v in p["variante"].items() if L not in p["corecte"]]

    def potrivire(r, ci):
        cr = cuvinte(r)
        return bool(cr) and sum(w in ci for w in cr) / len(cr) >= PRAG_SCURGERE

    gasite = []
    for ind in indicii:
        ci = set(cuvinte(ind["text"]))
        # un buletin care le conține și pe cele greșite nu arată spre răspuns (Maria trebuie să judece)
        if any(potrivire(g, ci) for g in gresite):
            continue
        for r in raspunsuri:
            if potrivire(r, ci):
                gasite.append(f"„{r}” în indiciul „{ind['text'][:60]}…”")
    return gasite


def verifica_fisier(cale, ids, erori):
    with open(cale, encoding="utf-8") as f:
        doc = json.load(f)
    cap = doc["chapter_id"]
    def err(msg):
        erori.append(f"{cap}: {msg}")
    for k in ("chapter_id", "materie", "titlu", "pagini", "subteme", "probleme"):
        if k not in doc:
            err(f"lipsește câmpul {k}")
    if doc["materie"] not in ("biologie", "chimie"):
        err("materie invalidă")
    litere, formate, tipuri, dif = (collections.Counter() for _ in range(4))
    texte_gresite, termometre = {}, [0]
    for p in doc["probleme"]:
        pid = p.get("id", "?")
        if pid in ids:
            err(f"id duplicat {pid}")
        ids.add(pid)
        for k in ("subtema", "tip", "dificultate", "format", "pacient", "plangere", "indicii",
                  "enunt", "variante", "corecte", "explicatie_muffy", "pagina"):
            if k not in p or p[k] in (None, ""):
                err(f"{pid}: lipsește {k}")
        if p.get("subtema") not in doc["subteme"]:
            err(f"{pid}: subtemă necunoscută")
        if sorted(p["variante"]) != LITERE or any(not v.strip() for v in p["variante"].values()):
            err(f"{pid}: trebuie exact 5 variante A-E nevide")
        if len(set(p["variante"].values())) != 5:
            err(f"{pid}: variante identice")
        c = p["corecte"]
        if not c or any(x not in LITERE for x in c) or len(set(c)) != len(c):
            err(f"{pid}: corecte invalide {c}")
        if p["tip"] not in TIPURI:
            err(f"{pid}: tip necunoscut {p['tip']}")
        if len(c) != 1:  # la UMF fiecare întrebare are un singur răspuns corect
            err(f"{pid}: trebuie exact 1 literă corectă, are {c}")
        if p["tip"] == "grupat":
            af = p.get("afirmatii") or {}
            if sorted(af) != ["1", "2", "3", "4"] or len(set(af.values())) != 4 or any(not v.strip() for v in af.values()):
                err(f"{pid}: complementul grupat cere 4 afirmații distincte, numerotate 1-4")
            if c and p.get("afirmatii_corecte") not in TIPAR_GRUPAT.get(c[0], []):
                err(f"{pid}: afirmațiile corecte {p.get('afirmatii_corecte')} nu se potrivesc cu litera {c[0]}")
        elif "afirmatii" in p:
            err(f"{pid}: afirmații numerotate doar la complementul grupat")
        if p["dificultate"] not in (1, 2, 3):
            err(f"{pid}: dificultate invalidă")
        fmt = p["format"]
        bio = cap in CAPITOLE_NOI
        if fmt not in FORMATE:
            err(f"{pid}: format necunoscut {fmt}")
        else:
            lo, hi = (FORMATE_BIO if bio else FORMATE)[fmt]
            if not lo <= len(p["indicii"]) <= hi:
                err(f"{pid}: {fmt} cu {len(p['indicii'])} indicii")
        for ind in p["indicii"] + (p.get("investigatii") or []):
            if ind.get("unealta") not in UNELTE or not ind.get("text"):
                err(f"{pid}: indiciu invalid {ind}")
        inv = p.get("investigatii")
        if fmt == "alege_investigatia":
            if not inv or len(inv) != 3 or sum(bool(x.get("util")) for x in inv) != 1:
                err(f"{pid}: alege_investigatia cere 3 investigații, exact una utilă")
            elif len({x["unealta"] for x in inv}) != 3:
                err(f"{pid}: cele 3 investigații trebuie să folosească unelte diferite")
            for x in inv:
                if not x.get("util"):
                    t = x["text"].strip().lower()
                    if x["unealta"] == "termometru":
                        termometre[0] += 1
                    if t in texte_gresite:
                        err(f"{pid}: investigație greșită repetată identic din {texte_gresite[t]}")
                    texte_gresite.setdefault(t, pid)
        elif inv:
            err(f"{pid}: investigații în afara formatului alege_investigatia")
        if bio:
            if p.get("document"):
                err(f"{pid}: la biologie documentul se arată doar printr-o unealtă, nu de la început")
            for s_ in scurgeri(p):
                err(f"{pid}: indiciul dă răspunsul: {s_}")
            propozitii = [x for x in re.split(r"(?<=[.!?…])\s+", p["plangere"].strip("„”\" ")) if x]
            if all(x.rstrip("”\" ").endswith("?") for x in propozitii):
                err(f"{pid}: plângerea e doar o întrebare; pacientul trebuie să spună ce s-a întâmplat")
        elif (fmt == "dosarul_pacientului") != bool(p.get("document")):
            err(f"{pid}: document doar (și obligatoriu) la dosarul_pacientului")
        for L in c:
            litere[L] += 1
        formate[fmt] += 1
        tipuri[p["tip"]] += 1
        dif[p["dificultate"]] += 1
    if termometre[0] > MAX_TERMOMETRU:
        err(f"termometrul e investigație greșită de {termometre[0]} ori (maxim {MAX_TERMOMETRU}): "
            "folosește-l doar când febra contează")
    # pachete de câte 10 (doar ultimul poate fi mai mic), fiecare bine amestecat
    pachete = collections.defaultdict(list)
    for p in doc["probleme"]:
        if not isinstance(p.get("pachet"), int) or p["pachet"] < 1:
            err(f"{p.get('id')}: lipsește pachet")
        else:
            pachete[p["pachet"]].append(p)
    nrs = sorted(pachete)
    if nrs != list(range(1, len(nrs) + 1)):
        err(f"pachete nenumerotate consecutiv: {nrs}")
    for k in nrs:
        caz = pachete[k]
        if len(caz) != MARIME_PACHET and k != nrs[-1] or len(caz) > MARIME_PACHET:
            err(f"pachetul {k} are {len(caz)} cazuri (trebuie {MARIME_PACHET}; doar ultimul poate fi mai mic)")
        f = collections.Counter(x["format"] for x in caz)
        if max(f.values()) > 3:
            err(f"pachetul {k}: un format apare de mai mult de 3 ori {dict(f)}")
        if f["alege_investigatia"] > 2:
            err(f"pachetul {k}: alege_investigatia de mai mult de 2 ori")
        s = collections.Counter(x["subtema"] for x in caz)
        if max(s.values()) > 3:
            err(f"pachetul {k}: o subtemă apare de mai mult de 3 ori")
        pc = collections.Counter(x["pacient"].split(",")[0] for x in caz)
        if max(pc.values()) > 2:
            err(f"pachetul {k}: același pacient de mai mult de 2 ori {pc.most_common(1)}")
        lt = collections.Counter(L for x in caz for L in x["corecte"])
        if max(lt.values()) > sum(lt.values()) // 5 + 2:
            err(f"pachetul {k}: litere corecte neechilibrate {dict(lt)}")
    if nrs:
        p1 = pachete[1]
        if sum(x["dificultate"] == 3 for x in p1) > 1:
            err("pachetul 1 trebuie să fie blând: cel mult un caz de dificultate 3")
        medii = [sum(x["dificultate"] for x in pachete[k]) / len(pachete[k]) for k in nrs]
        if medii[0] > min(medii) + 0.01 or medii[-1] < max(medii[:-1]) - 0.3:
            err(f"dificultatea pachetelor nu crește: {[round(m, 1) for m in medii]}")
    n = len(doc["probleme"])
    minim = MINIM.get(cap, MINIM_BIO if doc["materie"] == "biologie" else MINIM_CHIM)
    if n < minim:
        err(f"doar {n} cazuri, ținta e minimum {minim}")
    total_c = sum(litere.values())
    if total_c and max(litere.values()) - min(litere[L] for L in LITERE) > max(2, total_c // 15):
        err(f"litere corecte neechilibrate: {dict(litere)}")
    return cap, doc["titlu"], n, litere, formate, tipuri, dif


def main():
    erori, ids, total = [], set(), 0
    for cale in sorted(glob.glob(os.path.join(AICI, "*.json"))):
        cap, titlu, n, litere, formate, tipuri, dif = verifica_fisier(cale, ids, erori)
        total += n
        print(f"\n{cap} — {titlu}: {n} cazuri (contor în joc: 0/{n})")
        print("  litere corecte:", " ".join(f"{L}={litere[L]}" for L in LITERE))
        print("  formate:", ", ".join(f"{k}={v}" for k, v in sorted(formate.items())))
        print("  tipuri:", dict(tipuri), " dificultăți:", dict(sorted(dif.items())))
        print(f"  pachete de câte {MARIME_PACHET}: {-(-n // MARIME_PACHET)} (Maria vede la început doar pachetul 1: 0/{min(n, MARIME_PACHET)})")
    print(f"\nTOTAL: {total} cazuri")
    if erori:
        print("\nERORI:")
        for e in erori:
            print("  -", e)
        sys.exit(1)
    print("Nicio eroare.")


if __name__ == "__main__":
    main()
