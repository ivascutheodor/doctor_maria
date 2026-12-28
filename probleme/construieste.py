# -*- coding: utf-8 -*-
"""Construiește fișierele JSON ale capitolelor din sursele text din probleme/surse/.

Fiecare problemă este un CAZ de pacient. Format sursă (un fișier .txt per capitol):
    @chapter bio_01_alcatuirea_corpului_uman
    @materie biologie
    @titlu Alcătuirea corpului uman
    @pagini 4-12
    @prefix bio01

    ## Numele subtemei                 (setează subtema curentă)
    ? S 2 p6 R                         (tip S/K/C = complement simplu / complement grupat / calcul,
                                        dificultate 1-3, pagina, format - vezi FORMATE)
    @ Mama                             (pacientul: cine vine la clinică)
    » Ce spune pacientul, cu vorbele lui (plângerea)
    ! stetoscop | ce descoperă Maria   (indiciu de examinare; maximum 2)
    !+ analize | rezultat util         (doar la formatul I: 3 investigații, exact una utilă)
    !- lupa | rezultat care nu ajută
    & fișă de analize | textul documentului   (doar la formatul D: ce aduce pacientul)
    Enunțul întrebării (poate avea mai multe rânduri)
    + variantă corectă
    - variantă greșită                 (S/C: exact 5 variante, una corectă;
                                        K: exact 4 afirmații, oricâte corecte după cheia UMF)
    = explicația lui Muffy

Tipurile urmează proba UMF „Carol Davila” (2026): fiecare întrebare are UN SINGUR
răspuns corect, A–E. La complement simplu se alege o variantă din cinci. La complement
grupat se judecă patru afirmații numerotate 1–4, iar răspunsul e codul din CHEIE_GRUPAT
(A = 1,2,3; B = 1,3; C = 2,4; D = doar 4; E = toate patru corecte sau toate false).

Ordinea variantelor din sursă nu contează: scriptul le așază în A–E (la grupat: afirmațiile
în 1–4), determinist (seed fix). De aceea explicațiile nu pomenesc niciodată litere sau numere
de afirmații.
- La întrebările cu o singură variantă corectă (simplu și calcul), fiecare capitol primește
  un „sac” cu toate cele cinci litere în număr egal (diferență de cel mult 1), amestecat la
  întâmplare. Amestecul e refăcut până când nu există nicio literă de 3 ori la rând și nicio
  scară de tipul A, B, C, D (nici invers, nici din 2 în 2), ca să nu se vadă un tipar. Varianta
  corectă se pune pe litera din sac, iar cele greșite se amestecă pe locurile rămase.
- La complement grupat litera vine din câte afirmații sunt adevărate (CHEIE_GRUPAT), deci se
  poate alege doar între B și C (două adevărate); de aceea se numără separat.
"""
import collections, json, os, random, sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

AICI = os.path.dirname(os.path.abspath(__file__))
SURSE = os.path.join(AICI, "surse")
LITERE = "ABCDE"
TIPURI = {"S": "simplu", "K": "grupat", "C": "calcul"}
# Cheia oficială a întrebărilor cu complement grupat (caietele UMF „Carol Davila”).
CHEIE_GRUPAT = {
    "A": "dacă numai soluțiile 1, 2 și 3 sunt corecte",
    "B": "dacă numai soluțiile 1 și 3 sunt corecte",
    "C": "dacă numai soluțiile 2 și 4 sunt corecte",
    "D": "dacă numai soluția 4 este corectă",
    "E": "dacă toate cele patru soluții sunt corecte sau sunt false",
}
TIPAR_GRUPAT = {"A": (1, 1, 1, 0), "B": (1, 0, 1, 0), "C": (0, 1, 0, 1), "D": (0, 0, 0, 1),
                "E": None}  # E: (1,1,1,1) sau (0,0,0,0)
UNELTE = {"stetoscop", "termometru", "intrebare", "lupa", "analize", "microscop", "laborator",
          # uneltele laboratorului (chimie)
          "apa_de_brom", "permanganat", "flacara", "reactiv", "cantar", "caiet", "trusa"}
# cod -> (nume format, număr minim și maxim de indicii)
FORMATE = {
    "R": ("consultatie_rapida", 1, 1),
    "I": ("alege_investigatia", 0, 0),
    "D": ("dosarul_pacientului", 0, 0),
    "Q": ("intrebarea_pacientului", 0, 1),
    "G": ("muffy_a_gresit", 0, 1),
    "O": ("pune_in_ordine", 0, 1),
    "L": ("laboratorul", 0, 2),
    # Laboratorul (chimie, Theo 21.12.2026): pe masă e ceva nelămurit sau ceva n-a mers;
    # Maria face 1-2 teste, apoi trage concluzia. Lab formats: a bench situation, 1-2 tests.
    "N": ("proba_necunoscuta", 1, 2),
    "X": ("experiment_ratat", 1, 2),
    "E": ("eticheta_gresita", 1, 2),
    "T": ("cantarul", 1, 2),
    "O": ("comanda", 1, 2),
}
FORMATE_PE_MATERIE = {"biologie": set("RDLI"), "chimie": set("NXETOI")}
# La biologie (Theo, 20.12.2026): nimic nu se dă de la început. Fiecare caz are 1-2 pași de
# examinare, iar documentul pacientului apare doar ca rezultat al unei unelte, nu separat.
# Biology: every case needs 1-2 examination steps and no up-front document.
FORMATE_BIO = {k: (v[0], 0, 0) if k == "I" else (v[0], 1, 2) for k, v in FORMATE.items()}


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


MAX_LA_RAND = 2  # aceeași literă corectă de cel mult 2 ori la rând


def are_tipar(litere):
    """Adevărat dacă șirul are un tipar vizibil: aceeași literă de 3 ori la rând sau o
    „scară” de 4 litere cu același pas (A B C D, E D C B, A C E B...)."""
    idx = [LITERE.index(L) for L in litere]
    for i in range(len(idx) - MAX_LA_RAND):
        if len(set(idx[i:i + MAX_LA_RAND + 1])) == 1:
            return True
    for i in range(len(idx) - 3):
        pasi = {(idx[i + k + 1] - idx[i + k]) % 5 for k in range(3)}
        if len(pasi) == 1 and pasi != {0}:
            return True
    return False


def sac_de_litere(n, rnd):
    """n litere, fiecare din A–E de n//5 sau n//5 + 1 ori, într-o ordine fără tipar."""
    rest = rnd.sample(LITERE, n % 5)  # care litere primesc câte una în plus
    sac = [L for L in LITERE for _ in range(n // 5)] + rest
    for _ in range(100000):
        rnd.shuffle(sac)
        if not are_tipar(sac):
            return sac
    sys.exit(f"nu am găsit o ordine fără tipar pentru {n} litere")


def aseaza(meta, probleme):
    rnd = random.Random("muffy-" + meta["chapter"])
    numar = {L: 0 for L in LITERE}  # doar complement grupat
    tinte = iter(sac_de_litere(sum(p["tip"] != "grupat" for p in probleme), rnd))
    rezultat = []
    for i, p in enumerate(probleme, 1):
        loc = f'{meta.get("chapter")} (rândul {p["linie"]})'
        nc = sum(c for c, _ in p["opt"])
        if p["tip"] == "grupat":
            if len(p["opt"]) != 4:
                sys.exit(f"{loc}: complementul grupat are {len(p['opt'])} afirmații, trebuie 4")
        else:
            if len(p["opt"]) != 5:
                sys.exit(f"{loc}: are {len(p['opt'])} variante, trebuie 5")
            if nc != 1:
                sys.exit(f"{loc}: tip {p['tip']} cu {nc} corecte, trebuie exact 1")
        if not p["explicatie"] or not p["pacient"] or not p["plangere"] or not p["enunt"]:
            sys.exit(f"{loc}: lipsește pacientul, plângerea, enunțul sau explicația")
        bio = meta.get("materie") == "biologie"
        fnume, imin, imax = (FORMATE_BIO if bio else FORMATE)[p["format"]]
        if not imin <= len(p["indicii"]) <= imax:
            sys.exit(f"{loc}: formatul {fnume} cere {imin}-{imax} indicii, are {len(p['indicii'])}")
        if p["format"] == "I":
            if len(p["investigatii"]) != 3 or sum(x["util"] for x in p["investigatii"]) != 1:
                sys.exit(f"{loc}: alege_investigatia cere 3 investigații, exact una utilă")
        elif p["investigatii"]:
            sys.exit(f"{loc}: investigații permise doar la formatul alege_investigatia")
        if p["format"] not in FORMATE_PE_MATERIE.get(meta.get("materie"), FORMATE):
            sys.exit(f"{loc}: formatul {fnume} nu se folosește la {meta.get('materie')}")
        if p["document"] is not None:
            sys.exit(f"{loc}: documentul se arată doar printr-o unealtă (rând !), nu de la început")
        if p["tip"] == "grupat":
            adev = [o for o in p["opt"] if o[0]]
            fals = [o for o in p["opt"] if not o[0]]
            if nc == 3:
                pos = {"A": adev + fals}
            elif nc == 1:
                pos = {"D": fals + adev}
            elif nc in (0, 4):
                pos = {"E": list(p["opt"])}
            else:  # 2 corecte: 1 și 3 (B) sau 2 și 4 (C), după cum echilibrează capitolul
                pos = {"B": [adev[0], fals[0], adev[1], fals[1]],
                       "C": [fals[0], adev[0], fals[1], adev[1]]}
                if rnd.random() < 0.5:
                    pos = dict(reversed(list(pos.items())))
            litera = min(pos, key=lambda L: numar[L])
            numar[litera] += 1
            afirm = pos[litera]
            rezultat.append({
                "id": f'{meta["prefix"]}-{i:03d}', "subtema": p["subtema"], "tip": p["tip"],
                "dificultate": p["dificultate"], "format": fnume, "pacient": p["pacient"],
                "plangere": p["plangere"], "indicii": p["indicii"],
                "investigatii": p["investigatii"] or None, "document": p["document"], "enunt": p["enunt"],
                "afirmatii": {str(k + 1): afirm[k][1] for k in range(4)},
                "afirmatii_corecte": [k + 1 for k in range(4) if afirm[k][0]],
                "variante": dict(CHEIE_GRUPAT), "corecte": [litera],
                "explicatie_muffy": p["explicatie"], "pagina": p["pagina"]})
            continue
        tinta = next(tinte)
        gresite = [text for ok, text in p["opt"] if not ok]
        rnd.shuffle(gresite)
        variante = {}
        for L in LITERE:
            variante[L] = next(text for ok, text in p["opt"] if ok) if L == tinta else gresite.pop()
        corecte = [tinta]
        rezultat.append({
            "id": f'{meta["prefix"]}-{i:03d}', "subtema": p["subtema"], "tip": p["tip"],
            "dificultate": p["dificultate"], "format": fnume, "pacient": p["pacient"],
            "plangere": p["plangere"], "indicii": p["indicii"],
            "investigatii": p["investigatii"] or None, "document": p["document"], "enunt": p["enunt"], "variante": variante, "corecte": corecte,
            "explicatie_muffy": p["explicatie"], "pagina": p["pagina"]})
    return rezultat


MARIME_PACHET = 10
MAX_FORMAT_PACHET = 3      # același format de cel mult 3 ori într-un pachet
MAX_FORMAT_PACHET_BIO = 4  # biologia are doar 4 formate (fără lecții recitate), deci 4
MAX_INVESTIGATIE_PACHET = 2
MAX_SUBTEMA_PACHET = 3
MAX_PACIENT_PACHET = 2
MAX_GRELE_PACHET_1 = 1     # pachetul 1 e cel blând: cel mult un caz de dificultate 3


def penalizare_pachet(cazuri, nr_pachet, subteme, max_format=MAX_FORMAT_PACHET):
    """Cât de mult încalcă un pachet regulile de amestec (0 = perfect)."""
    pen = 0
    for c, lim in ((collections.Counter(x["format"] for x in cazuri), max_format),
                   (collections.Counter(x["subtema"] for x in cazuri), MAX_SUBTEMA_PACHET),
                   (collections.Counter(x["pacient"].split(",")[0] for x in cazuri), MAX_PACIENT_PACHET)):
        pen += sum(max(0, v - lim) for v in c.values()) * 100
    inv = sum(x["format"] == "alege_investigatia" for x in cazuri)
    pen += max(0, inv - MAX_INVESTIGATIE_PACHET) * 100
    # literele se echilibrează doar la întrebările cu o variantă (grupatul are litera fixă)
    litere = collections.Counter(L for x in cazuri if x["tip"] != "grupat" for L in x["corecte"])
    total = sum(litere.values())
    pen += max(0, max(litere.values(), default=0) - (total // 5 + 2)) * 100
    if nr_pachet == 1:
        pen += max(0, sum(x["dificultate"] == 3 for x in cazuri) - MAX_GRELE_PACHET_1) * 100
        pen += sum(x["dificultate"] for x in cazuri) * 2  # cât mai blând (mereu < 100)
        # pachetul 1 atinge cât mai multe subteme
        pen += (min(len(subteme), len(cazuri)) - len({x["subtema"] for x in cazuri})) * 5
    return pen


PRET_MUTARE = 50           # cât costă să muți un caz care avea deja un pachet (o regulă încălcată = 100)


def pachete_vechi(meta):
    """Pachetele din JSON-ul existent (id -> pachet), ca să nu se amestece cazurile deja deblocate de Maria."""
    cale = os.path.join(AICI, meta["chapter"] + ".json")
    if not os.path.exists(cale):
        return {}
    with open(cale, encoding="utf-8") as f:
        return {p["id"]: p["pachet"] for p in json.load(f)["probleme"]}


def imparte_in_pachete(meta, lista, subteme, vechi):
    """Pune fiecărui caz câmpul "pachet" (1, 2, 3...): pachete de 10, de la blând la greu.

    Cazurile vechi își păstrează pachetul (se mută doar dacă altfel s-ar încălca o regulă);
    cele noi umplu locurile rămase, tot de la blând la greu."""
    rnd = random.Random("pachete-" + meta["chapter"])
    max_format = MAX_FORMAT_PACHET_BIO if meta.get("materie") == "biologie" else MAX_FORMAT_PACHET
    n = len(lista)
    ordine = sorted(range(n), key=lambda i: (lista[i]["dificultate"], rnd.random()))
    pachet = [vechi.get(p["id"], 0) for p in lista]
    ocupate = collections.Counter(pachet)
    libere = [k for k in range(1, -(-n // MARIME_PACHET) + 1)
              for _ in range(min(MARIME_PACHET, n - (k - 1) * MARIME_PACHET) - ocupate[k])]
    for i, k in zip([i for i in ordine if not pachet[i]], libere):
        pachet[i] = k
    pret = [PRET_MUTARE if p["id"] in vechi else 1 for p in lista]
    ideal = list(pachet)
    k = max(pachet)

    def cost_pachet(p):
        cazuri = [lista[i] for i in range(n) if pachet[i] == p]
        return penalizare_pachet(cazuri, p, subteme, max_format)

    def cost_dif(i):  # cât de departe e cazul de locul lui după dificultate
        return abs(pachet[i] - ideal[i]) * pret[i]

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
        rele = imparte_in_pachete(meta, lista, subteme, pachete_vechi(meta))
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
