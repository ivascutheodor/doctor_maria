# -*- coding: utf-8 -*-
"""Construiește fișierele JSON ale capitolelor din sursele text din probleme/surse/.

Fiecare problemă este un CAZ de pacient. Format sursă (un fișier .txt per capitol):
    @chapter bio_01_alcatuirea_corpului_uman
    @materie biologie
    @titlu Alcătuirea corpului uman
    @pagini 4-12
    @prefix bio01

    ## Numele subtemei                 (setează subtema curentă)
    ? S 2 p6 R                         (tip S/M/C = simplu/multiplu/calcul, dificultate 1-3, pagina, format - vezi FORMATE)
    @ Mama                             (pacientul: cine vine la clinică)
    » Ce spune pacientul, cu vorbele lui (plângerea)
    ! stetoscop | ce descoperă Maria   (indiciu de examinare; maximum 2)
    !+ analize | rezultat util         (doar la formatul I: 3 investigații, exact una utilă)
    !- lupa | rezultat care nu ajută
    & fișă de analize | textul documentului   (doar la formatul D: ce aduce pacientul)
    Enunțul întrebării (poate avea mai multe rânduri)
    + variantă corectă
    - variantă greșită                 (exact 5 variante în total)
    = explicația lui Muffy

Ordinea variantelor din sursă nu contează: scriptul le așază în A–E astfel încât
literele corecte să fie distribuite uniform în fiecare capitol (determinist, seed fix).
De aceea explicațiile nu pomenesc niciodată litere.
"""
import collections, itertools, json, os, random, sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

AICI = os.path.dirname(os.path.abspath(__file__))
SURSE = os.path.join(AICI, "surse")
LITERE = "ABCDE"
TIPURI = {"S": "simplu", "M": "multiplu", "C": "calcul"}
UNELTE = {"stetoscop", "termometru", "intrebare", "lupa", "analize", "microscop", "laborator"}
# cod -> (nume format, număr minim și maxim de indicii)
FORMATE = {
    "R": ("consultatie_rapida", 1, 1),
    "I": ("alege_investigatia", 0, 0),
    "D": ("dosarul_pacientului", 0, 0),
    "Q": ("intrebarea_pacientului", 0, 1),
    "G": ("muffy_a_gresit", 0, 1),
    "O": ("pune_in_ordine", 0, 1),
    "L": ("laboratorul", 0, 2),
}


def parseaza(cale):
    meta, probleme, subteme = {}, [], []
    subtema, cur = None, None
    with open(cale, encoding="utf-8") as f:
        linii = f.read().splitlines()

    def inchide():
        nonlocal cur
        if cur:
            cur["enunt"] = " ".join(cur["enunt"]).strip()
            probleme.append(cur)
        cur = None

    def eroare(nr, msg):
        sys.exit(f"{os.path.basename(cale)}:{nr}: {msg}")

    for nr, l in enumerate(linii, 1):
        s = l.strip()
        if not s:
            continue
        if s.startswith("@") and cur is None and not s.startswith("@ "):
            k, _, v = s[1:].partition(" ")
            meta[k] = v.strip()
        elif s.startswith("## "):
            inchide()
            subtema = s[3:].strip()
            if subtema not in subteme:
                subteme.append(subtema)
        elif s.startswith("? "):
            inchide()
            p = s[2:].split()
            if (len(p) != 4 or p[0] not in TIPURI or p[1] not in "123" or not p[2].startswith("p")
                    or p[3] not in FORMATE):
                eroare(nr, f"antet greșit: {s}")
            cur = {"subtema": subtema, "tip": TIPURI[p[0]], "dificultate": int(p[1]),
                   "pagina": int(p[2][1:]), "format": p[3], "pacient": None, "plangere": None,
                   "indicii": [], "investigatii": [], "document": None,
                   "enunt": [], "opt": [], "explicatie": "", "linie": nr}
        elif cur is None:
            eroare(nr, f"text în afara unei probleme: {s}")
        elif s.startswith("@ "):
            cur["pacient"] = s[2:].strip()
        elif s.startswith("» "):
            cur["plangere"] = s[2:].strip()
        elif s.startswith("!"):
            marcaj, rest = s[:2], s[2:]
            unealta, _, text = rest.partition("|")
            unealta = unealta.strip()
            if unealta not in UNELTE:
                eroare(nr, f"unealtă necunoscută: {unealta}")
            if marcaj in ("!+", "!-"):
                cur["investigatii"].append({"unealta": unealta, "text": text.strip(),
                                            "util": marcaj == "!+"})
            else:
                cur["indicii"].append({"unealta": unealta, "text": text.strip()})
        elif s.startswith("& "):
            tip, _, text = s[2:].partition("|")
            cur["document"] = {"tip": tip.strip(), "text": text.strip()}
        elif s[:2] in ("+ ", "- "):
            cur["opt"].append((s[0] == "+", s[2:].strip()))
        elif s.startswith("= "):
            cur["explicatie"] = (cur["explicatie"] + " " + s[2:].strip()).strip()
        elif cur["opt"]:
            if cur["explicatie"]:
                cur["explicatie"] += " " + s
            else:
                eroare(nr, f"rând neașteptat după variante: {s}")
        else:
            cur["enunt"].append(s)
    inchide()
    return meta, subteme, probleme


def aseaza(meta, probleme):
    rnd = random.Random("muffy-" + meta["chapter"])
    numar = {L: 0 for L in LITERE}
    perms = list(itertools.permutations(range(5)))
    rezultat = []
    for i, p in enumerate(probleme, 1):
        loc = f'{meta.get("chapter")} (rândul {p["linie"]})'
        if len(p["opt"]) != 5:
            sys.exit(f"{loc}: are {len(p['opt'])} variante, trebuie 5")
        nc = sum(c for c, _ in p["opt"])
        if p["tip"] in ("simplu", "calcul") and nc != 1:
            sys.exit(f"{loc}: tip {p['tip']} cu {nc} corecte")
        if p["tip"] == "multiplu" and not 1 <= nc <= 4:
            sys.exit(f"{loc}: multiplu cu {nc} corecte")
        if not p["explicatie"] or not p["pacient"] or not p["plangere"] or not p["enunt"]:
            sys.exit(f"{loc}: lipsește pacientul, plângerea, enunțul sau explicația")
        fnume, imin, imax = FORMATE[p["format"]]
        if not imin <= len(p["indicii"]) <= imax:
            sys.exit(f"{loc}: formatul {fnume} cere {imin}-{imax} indicii, are {len(p['indicii'])}")
        if p["format"] == "I":
            if len(p["investigatii"]) != 3 or sum(x["util"] for x in p["investigatii"]) != 1:
                sys.exit(f"{loc}: alege_investigatia cere 3 investigații, exact una utilă")
        elif p["investigatii"]:
            sys.exit(f"{loc}: investigații permise doar la formatul alege_investigatia")
        if (p["format"] == "D") != (p["document"] is not None):
            sys.exit(f"{loc}: documentul apare doar (și obligatoriu) la dosarul_pacientului")
        rnd.shuffle(perms)
        best, scor_best = None, None
        for perm in perms:  # perm[k] = indexul variantei din sursă pus pe litera k
            corecte = [LITERE[k] for k in range(5) if p["opt"][perm[k]][0]]
            scor = sum((numar[L] + (L in corecte)) ** 2 for L in LITERE)
            if scor_best is None or scor < scor_best:
                best, scor_best = perm, scor
        variante = {LITERE[k]: p["opt"][best[k]][1] for k in range(5)}
        corecte = [LITERE[k] for k in range(5) if p["opt"][best[k]][0]]
        for L in corecte:
            numar[L] += 1
        rezultat.append({
            "id": f'{meta["prefix"]}-{i:03d}', "subtema": p["subtema"], "tip": p["tip"],
            "dificultate": p["dificultate"], "format": fnume, "pacient": p["pacient"],
            "plangere": p["plangere"], "indicii": p["indicii"],
            "investigatii": p["investigatii"] or None, "document": p["document"], "enunt": p["enunt"], "variante": variante, "corecte": corecte,
            "explicatie_muffy": p["explicatie"], "pagina": p["pagina"]})
    return rezultat


MARIME_PACHET = 10
MAX_FORMAT_PACHET = 3      # același format de cel mult 3 ori într-un pachet
MAX_INVESTIGATIE_PACHET = 2
MAX_SUBTEMA_PACHET = 3
MAX_PACIENT_PACHET = 2
MAX_GRELE_PACHET_1 = 1     # pachetul 1 e cel blând: cel mult un caz de dificultate 3


def penalizare_pachet(cazuri, nr_pachet, subteme):
    """Cât de mult încalcă un pachet regulile de amestec (0 = perfect)."""
    pen = 0
    for c, lim in ((collections.Counter(x["format"] for x in cazuri), MAX_FORMAT_PACHET),
                   (collections.Counter(x["subtema"] for x in cazuri), MAX_SUBTEMA_PACHET),
                   (collections.Counter(x["pacient"].split(",")[0] for x in cazuri), MAX_PACIENT_PACHET)):
        pen += sum(max(0, v - lim) for v in c.values()) * 100
    inv = sum(x["format"] == "alege_investigatia" for x in cazuri)
    pen += max(0, inv - MAX_INVESTIGATIE_PACHET) * 100
    litere = collections.Counter(L for x in cazuri for L in x["corecte"])
    total = sum(litere.values())
    pen += max(0, max(litere.values(), default=0) - (total // 5 + 2)) * 100
    if nr_pachet == 1:
        pen += max(0, sum(x["dificultate"] == 3 for x in cazuri) - MAX_GRELE_PACHET_1) * 100
        pen += sum(x["dificultate"] for x in cazuri) * 2  # cât mai blând (mereu < 100)
        # pachetul 1 atinge cât mai multe subteme
        pen += (min(len(subteme), len(cazuri)) - len({x["subtema"] for x in cazuri})) * 5
    return pen


def imparte_in_pachete(meta, lista, subteme):
    """Pune fiecărui caz câmpul "pachet" (1, 2, 3...): pachete de 10, de la blând la greu."""
    rnd = random.Random("pachete-" + meta["chapter"])
    n = len(lista)
    ordine = sorted(range(n), key=lambda i: (lista[i]["dificultate"], rnd.random()))
    pachet = [0] * n
    for rang, i in enumerate(ordine):
        pachet[i] = rang // MARIME_PACHET + 1
    ideal = list(pachet)
    k = max(pachet)

    def cost_pachet(p):
        cazuri = [lista[i] for i in range(n) if pachet[i] == p]
        return penalizare_pachet(cazuri, p, subteme)

    def cost_dif(i):  # cât de departe e cazul de locul lui după dificultate
        return abs(pachet[i] - ideal[i])

    costuri = {p: cost_pachet(p) for p in range(1, k + 1)}
    for _ in range(40000):
        if not any(costuri.values()):
            break
        i, j = rnd.randrange(n), rnd.randrange(n)
        a, b = pachet[i], pachet[j]
        if a == b:
            continue
        inainte = costuri[a] + costuri[b] + cost_dif(i) + cost_dif(j)
        pachet[i], pachet[j] = b, a
        ca, cb = cost_pachet(a), cost_pachet(b)
        if ca + cb + cost_dif(i) + cost_dif(j) <= inainte:
            costuri[a], costuri[b] = ca, cb
        else:
            pachet[i], pachet[j] = a, b
    for i, p in enumerate(lista):
        p["pachet"] = pachet[i]
    return [p for p in range(1, k + 1) if costuri[p] >= 100]  # sub 100 = doar o subtemă lipsă în pachetul 1


def main():
    for nume in sorted(os.listdir(SURSE)):
        if not nume.endswith(".txt"):
            continue
        meta, subteme, probleme = parseaza(os.path.join(SURSE, nume))
        lista = aseaza(meta, probleme)
        rele = imparte_in_pachete(meta, lista, subteme)
        if rele:
            print(f'  atenție: {meta["chapter"]}: pachetele {rele} nu respectă toate regulile de amestec')
        doc = {"chapter_id": meta["chapter"], "materie": meta["materie"], "titlu": meta["titlu"],
               "pagini": meta["pagini"], "subteme": subteme, "probleme": lista}
        out = os.path.join(AICI, meta["chapter"] + ".json")
        with open(out, "w", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False, indent=1)
        npach = max(p["pachet"] for p in lista)
        print(f'{meta["chapter"]}: {len(lista)} probleme, {npach} pachete')


if __name__ == "__main__":
    main()
