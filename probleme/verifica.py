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
UNELTE_LAB = {"apa_de_brom", "permanganat", "flacara", "reactiv", "cantar", "caiet", "trusa", "lupa", "intrebare"}
UNELTE = {"stetoscop", "termometru", "intrebare", "lupa", "analize", "microscop", "laborator"} | UNELTE_LAB
FORMATE = {"consultatie_rapida": (1, 1), "alege_investigatia": (0, 0), "dosarul_pacientului": (0, 0),
           "intrebarea_pacientului": (0, 1), "muffy_a_gresit": (0, 1), "pune_in_ordine": (0, 1),
           "laboratorul": (0, 2),
           # laboratorul de chimie (Theo, 21.12.2026): o situație pe masa de lucru, 1-2 teste
           "proba_necunoscuta": (1, 2), "experiment_ratat": (1, 2), "eticheta_gresita": (1, 2),
           "cantarul": (1, 2), "comanda": (1, 2)}
FORMATE_CHIM = {"proba_necunoscuta", "experiment_ratat", "eticheta_gresita", "cantarul", "comanda",
                "alege_investigatia"}
MINIM = {"bio_02_sistemul_nervos": 60, "bio_03_analizatorii": 60}
MINIM_BIO, MINIM_CHIM = 40, 35
MARIME_PACHET = 10
MAX_TERMOMETRU = 1  # pe capitol, ca investigație greșită
# Litera corectă la întrebările cu o singură variantă (simplu + calcul), Theo 21.12.2026:
# toate cele cinci litere la fel de des și fără tipar vizibil.
MAX_LA_RAND = 2                # aceeași literă de cel mult 2 ori la rând (în ordinea cazurilor)
COTA_MIN, COTA_MAX = 0.17, 0.23  # pe tot setul, fiecare literă între 17% și 23%


def tipar_litere(litere):
    """Primul tipar vizibil din șir: o literă de 3+ ori la rând sau o „scară” de 4 cu același pas."""
    idx = [LITERE.index(L) for L in litere]
    for i in range(len(idx) - MAX_LA_RAND):
        if len(set(idx[i:i + MAX_LA_RAND + 1])) == 1:
            return f"{litere[i]} de {MAX_LA_RAND + 1} ori la rând de la cazul {i + 1}"
    for i in range(len(idx) - 3):
        pasi = {(idx[i + k + 1] - idx[i + k]) % 5 for k in range(3)}
        if len(pasi) == 1 and pasi != {0}:
            return f"scara {''.join(litere[i:i + 4])} de la cazul {i + 1}"
    return None
# Cheia complementului grupat, ca în caietele UMF „Carol Davila”: litera -> afirmațiile corecte
TIPAR_GRUPAT = {"A": [[1, 2, 3]], "B": [[1, 3]], "C": [[2, 4]], "D": [[4]], "E": [[1, 2, 3, 4], []]}
TIPURI = ("simplu", "grupat", "calcul")
# Biologie (Theo, 20.12.2026): fiecare caz pornește de la o problemă reală, Maria caută singură
# 1-2 indicii, nimic nu se dă de la început, iar niciun indiciu nu conține răspunsul.
FORMATE_BIO = {k: (0, 0) if k == "alege_investigatia" else (1, 2) for k in FORMATE}
PRAG_SCURGERE = 0.5   # cât din cuvintele răspunsului corect poate apărea într-un indiciu
CUVINTE_GOALE = set("si sau de la in cu pe din un una o e este sunt ca care nu se al ale a lui ei "
                    "mai pentru prin dupa sa ce cel cea cele cei lor fi are au fost doar ii il le "
                    "spre iar fara mult multe foarte ori".split())


# Biologie (Theo, 20-21.12.2026, „Doamna Rodica” e modelul): pacientul vine pentru că îl doare
# sau îi e rău LUI, iar întrebarea e despre problema lui (ce o produce, ce e afectat, ce faci).
# Fără lecții recitate, fără povești despre alt pacient, fără „în manual” sau „cum se clasifică”.
FORMATE_FARA_BIO = {"intrebarea_pacientului", "muffy_a_gresit", "pune_in_ordine"}
TIPARE_ENUNT_BIO = [
    (r"\bmanual", "pomenește manualul"),
    (r"\bclasific|\bîn ce categorie|\bdefini[tț]i", "cere o clasificare sau o definiție"),
    (r"\bse nume[sș]te\b|\bcum se cheamă|\bce termen\b|\betichet|\bnoteaz[aă]", "cere un nume, nu o judecată"),
    (r"\bMuffy (îi |le )?(explică|spune|enumeră|completează|încearcă|recită)", "Muffy recită o lecție"),
    (r"\bîi (spui|explici|răspunzi)\b|\bce le poate spune", "cere o explicație, nu o decizie"),
]
TIPARE_ENUNT_CHIM = [r for r in TIPARE_ENUNT_BIO if "nume" not in r[1]]
TIPARE_PLANGERE_BIO = [
    (r"\b(un|alt|unui|unei) pacient|\bpacientul\b|\bo pacientă|\bcoleg|\bvecin|\bprieten|\bbunic|"
     r"\bmama mea|\btata\b|\bfratele meu|\bsora mea|\bcopilul|\bfiica|\bfiul\b|\bso[tț]ul|"
     r"\bso[tț]ia|\bnepo[tț]|\belevii|\bun elev", "vorbește despre altcineva, nu despre el"),
    (r"\bam uitat|\bnu (în)?țeleg|\bce înseamnă|\bmi-a explicat|\bvreau să (știu|înțeleg)|"
     r"\bexplică-mi|\bla (școală|lucrarea)|\bprofa\b|\bpe planșă", "cere o lecție, nu ajutor"),
]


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
    simple, grupat = collections.Counter(), collections.Counter()
    sir_simple = []  # literele corecte ale întrebărilor cu o variantă, în ordinea cazurilor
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
        bio = doc["materie"] == "biologie"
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
            if fmt in FORMATE_FARA_BIO:
                err(f"{pid}: formatul {fmt} nu se folosește la biologie (producea lecții recitate)")
            for tipar, motiv in TIPARE_ENUNT_BIO:
                if re.search(tipar, p["enunt"], re.I):
                    err(f"{pid}: întrebarea {motiv}: „{p['enunt'][:70]}…”")
            for tipar, motiv in TIPARE_PLANGERE_BIO:
                if re.search(tipar, p["plangere"], re.I):
                    err(f"{pid}: plângerea {motiv}: „{p['plangere'][:70]}…”")
            propozitii = [x for x in re.split(r"(?<=[.!?…])\s+", p["plangere"].strip("„”\" ")) if x]
            if all(x.rstrip("”\" ").endswith("?") for x in propozitii):
                err(f"{pid}: plângerea e doar o întrebare; pacientul trebuie să spună ce s-a întâmplat")
        else:
            # Chimie (Theo, 21.12.2026): „testează asta și află asta”, despre lucruri cu care
            # oamenii chiar au de-a face; nimic dat de la început, niciun indiciu cu răspunsul.
            if p.get("document"):
                err(f"{pid}: documentul se arată doar printr-o unealtă, nu de la început")
            if fmt not in FORMATE_CHIM:
                err(f"{pid}: formatul {fmt} nu se folosește în laborator")
            for ind in p["indicii"] + (p.get("investigatii") or []):
                if ind.get("unealta") not in UNELTE_LAB:
                    err(f"{pid}: unealta {ind.get('unealta')} nu e o unealtă de laborator")
            for s_ in scurgeri(p):
                err(f"{pid}: indiciul dă răspunsul: {s_}")
            for tipar, motiv in TIPARE_ENUNT_CHIM:
                if re.search(tipar, p["enunt"], re.I):
                    err(f"{pid}: întrebarea {motiv}: „{p['enunt'][:70]}…”")
            for tipar, motiv in TIPARE_PLANGERE_BIO[1:]:
                if re.search(tipar, p["plangere"], re.I):
                    err(f"{pid}: situația {motiv}: „{p['plangere'][:70]}…”")
            propozitii = [x for x in re.split(r"(?<=[.!?…])\s+", p["plangere"].strip("„”\" ")) if x]
            if all(x.rstrip("”\" ").endswith("?") for x in propozitii):
                err(f"{pid}: situația e doar o întrebare; trebuie spus ce s-a întâmplat pe masa de lucru")
        for L in c:
            litere[L] += 1
            (grupat if p["tip"] == "grupat" else simple)[L] += 1
        if p["tip"] != "grupat" and len(c) == 1:
            sir_simple.append(c[0])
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
        lim = 4 if doc["materie"] == "biologie" else 3  # biologia are doar 4 formate
        if max(f.values()) > lim:
            err(f"pachetul {k}: un format apare de mai mult de {lim} ori {dict(f)}")
        if f["alege_investigatia"] > 2:
            err(f"pachetul {k}: alege_investigatia de mai mult de 2 ori")
        s = collections.Counter(x["subtema"] for x in caz)
        if max(s.values()) > 3:
            err(f"pachetul {k}: o subtemă apare de mai mult de 3 ori")
        pc = collections.Counter(x["pacient"].split(",")[0] for x in caz)
        # Theo, 23.12.2026: ar fi ciudat ca Maria să-și trateze familia
        for rud in set(pc) & {"Mama", "Tata", "Fratele", "Sora", "Bunicul", "Bunica"}:
            err(f"pachetul {k}: pacientul „{rud}” e din familia Mariei; alege altă persoană")
        if max(pc.values()) > 2:
            err(f"pachetul {k}: același pacient de mai mult de 2 ori {pc.most_common(1)}")
        lt = collections.Counter(L for x in caz if x["tip"] != "grupat" for L in x["corecte"])
        if lt and max(lt.values()) > sum(lt.values()) // 5 + 2:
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
    # o variantă corectă: fiecare literă de același număr de ori (±1) și fără tipar
    if simple and max(simple[L] for L in LITERE) - min(simple[L] for L in LITERE) > 1:
        err(f"litere corecte neechilibrate la întrebările cu o variantă: "
            f"{ {L: simple[L] for L in LITERE} } (diferența maximă permisă e 1)")
    t = tipar_litere(sir_simple)
    if t:
        err(f"literele corecte la întrebările cu o variantă au un tipar: {t}")
    return cap, doc["titlu"], n, litere, formate, tipuri, dif, simple, grupat


def main():
    erori, ids, total = [], set(), 0
    tot_simple, tot_grupat = collections.Counter(), collections.Counter()
    for cale in sorted(glob.glob(os.path.join(AICI, "*.json"))):
        cap, titlu, n, litere, formate, tipuri, dif, simple, grupat = verifica_fisier(cale, ids, erori)
        total += n
        tot_simple.update(simple)
        tot_grupat.update(grupat)
        print(f"\n{cap} — {titlu}: {n} cazuri (contor în joc: 0/{n})")
        print("  litere corecte, o variantă:", " ".join(f"{L}={simple[L]}" for L in LITERE),
              "| grupat:", " ".join(f"{L}={grupat[L]}" for L in LITERE))
        print("  formate:", ", ".join(f"{k}={v}" for k, v in sorted(formate.items())))
        print("  tipuri:", dict(tipuri), " dificultăți:", dict(sorted(dif.items())))
        print(f"  pachete de câte {MARIME_PACHET}: {-(-n // MARIME_PACHET)} (Maria vede la început doar pachetul 1: 0/{min(n, MARIME_PACHET)})")
    print(f"\nTOTAL: {total} cazuri")
    ns, ng = sum(tot_simple.values()), sum(tot_grupat.values())
    print(f"  litere corecte, o variantă ({ns}):", " ".join(f"{L}={tot_simple[L]}" for L in LITERE))
    print(f"  litere corecte, grupat ({ng}):", " ".join(f"{L}={tot_grupat[L]}" for L in LITERE))
    for L in LITERE:
        if ns and not COTA_MIN <= tot_simple[L] / ns <= COTA_MAX:
            erori.append(f"TOTAL: litera {L} e corectă la {tot_simple[L]}/{ns} întrebări cu o variantă "
                         f"({tot_simple[L] / ns:.0%}; trebuie între {COTA_MIN:.0%} și {COTA_MAX:.0%})")
    # La grupat litera vine din câte afirmații sunt adevărate (A = 3, B/C = 2, D = 1, E = 0 sau 4),
    # deci nu se poate amesteca: se schimbă doar rescriind afirmații. Aici doar avertizăm.
    rare = [L for L in LITERE if ng and tot_grupat[L] / ng < 0.10]
    if rare:
        print(f"  atenție (grupat): literele {', '.join(rare)} sunt rare; ca să apară mai des trebuie "
              "rescrise afirmații (A = 3 adevărate, D = doar a 4-a, E = toate sau niciuna)")
    if erori:
        print("\nERORI:")
        for e in erori:
            print("  -", e)
        sys.exit(1)
    print("Nicio eroare.")


if __name__ == "__main__":
    main()
