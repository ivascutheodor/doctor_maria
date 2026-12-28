# Clinica lui Muffy – banca de cazuri / case bank

> **RO** – Aici sunt toate cazurile (problemele) pentru joc, scrise de noi, după manualele de Biologie clasa a XI-a și Chimie clasa a X-a. Textul manualelor **nu** este în acest folder și nu se publică.
> **EN** – This folder holds every case (problem) for the game, written by us from the 11th-grade Biology and 10th-grade Chemistry textbooks. The textbook text is **not** in this folder and must never be published.

Fiecare problemă este un **caz de pacient**: un pacient vine cu o plângere, Dr. Maria (eventual) îl examinează, apoi răspunde la o întrebare în stil UMF. Răspunsul este întotdeauna un fapt din manual, iar Muffy explică la final.
Every problem is a **patient case**: a patient comes with a complaint, Dr. Maria may examine them, then answers a UMF-style question. The answer is always a textbook fact, and Muffy explains it at the end.

### Formatul UMF / The UMF format

Întrebările urmează proba de admitere UMF „Carol Davila” 2026 (Medicină: 60 biologie + 40 chimie; caietele și grilele corecte publicate de universitate). **Fiecare întrebare are un singur răspuns corect, A–E.** Există două tipuri:
- **complement simplu**: cinci variante, una corectă (`simplu`; la chimie și `calcul`);
- **complement grupat**: patru afirmații numerotate 1–4, iar răspunsul este un cod: **A** = numai 1, 2 și 3 corecte; **B** = numai 1 și 3; **C** = numai 2 și 4; **D** = numai 4; **E** = toate patru corecte sau toate false (`grupat`).

Questions follow the 2026 UMF "Carol Davila" admission test: every question has exactly one correct letter. *Complement simplu* = pick 1 of 5; *complement grupat* = judge four numbered statements and pick the code above.

**Biologie, de la Theo (20.12.2026):** pacientul vine cu o problemă reală (o durere, o lovitură, un simptom), nu cu o întrebare de manual. Nimic nu se arată de la început: Maria apasă pe 1–2 unelte ca să afle ceva, iar niciun indiciu nu conține cuvintele răspunsului corect (`verifica.py` respinge un indiciu care conține jumătate din cuvintele răspunsului, cu excepția unui buletin care le conține și pe cele greșite). Apoi urmează întrebarea A–E, ca la examen. Chimia va fi mutată în laborator și păstrează deocamdată vechile reguli.
**Biology:** the patient brings a real problem, nothing is shown up front, Maria taps 1–2 tools, and no clue contains the answer's words. Chemistry moves to the lab later and keeps the old rules for now.

Conținutul respectă tematica oficială 2026: din manualul de biologie **nu** se folosesc „Noțiuni elementare de igienă și patologie”, „Disfuncții endocrine” (p. 61), lucrările practice, temele și autoevaluarea. Când povestea pacientului pomenește o boală, întrebarea cere tot un fapt de anatomie sau fiziologie din programă.
Content follows the official 2026 syllabus: no hygiene/pathology sections, no p. 61 endocrine disorders, no lab practicals. A sick patient can be the story, but the question asks an in-syllabus fact.

---

## 1. Totaluri pe capitol / Totals per chapter

Maria **nu vede niciodată toată banca**. La fiecare capitol vede doar pachetul curent de 10 cazuri; următoarele 10 se deblochează după ce le termină pe acestea (vezi §4b). Contorul arată **corecte din prima / cazuri deblocate**: pornește de la `0/10`, iar după deblocare ajunge, de exemplu, `7/10` → `7/20`. N din tabel este doar rezerva totală a capitolului, nu ce vede ea.
Maria **never sees the whole bank**: per chapter she sees only the current pack of 10. The counter shows **first-try correct / unlocked** (`0/10`, then e.g. `7/10` → `7/20`). N below is only the chapter's total reserve.

| Fișier / File | Materie | Capitol | Pagini | Cazuri (N) | Pachete |
|---|---|---|---|---:|---|
| `bio_01_alcatuirea_corpului_uman.json` | biologie | Alcătuirea corpului uman | 4–12 | 60 | 6 |
| `bio_02_sistemul_nervos.json` | biologie | Sistemul nervos | 13–37 | 86 | 9 |
| `bio_03_analizatorii.json` | biologie | Analizatorii | 38–53 | 83 | 9 |
| `bio_04_glandele_endocrine.json` | biologie | Glandele endocrine | 54–62 | 60 | 6 |
| `bio_05_miscarea.json` | biologie | Mișcarea | 63–73 | 59 | 6 |
| `bio_06_digestia_si_absorbtia.json` | biologie | Digestia și absorbția | 74–83 | 62 | 7 |
| `chim_00_introducere.json` | chimie | Introducere în studiul chimiei organice | 5–16 | 49 | 5 |
| `chim_01_alcani.json` | chimie | Hidrocarburi. Alcani | 17–34 | 58 | 6 |
| `chim_02_alchene.json` | chimie | Alchene. Mase plastice | 35–54 | 54 | 6 |
| `chim_03_alchine.json` | chimie | Alchine. Acetilena | 55–64 | 44 | 5 |
| `chim_04_alcadiene.json` | chimie | Alcadiene. Cauciucul natural și sintetic | 65–70 | 60 | 6 |
| **Total** | | | | **675** | **71** |

Paginile sunt cele din manual (câmpul `pagini`). / Pages are textbook pages (the `pagini` field).

---

## 2. Structura fișierelor / File schema

Un fișier JSON pe capitol / one JSON file per chapter:

```json
{
  "chapter_id": "bio_06_digestia_si_absorbtia",
  "materie": "biologie",            // biologie | chimie
  "titlu": "Digestia și absorbția",
  "pagini": "74-83",
  "subteme": ["Digestia bucală", "..."],
  "probleme": [ { ...caz... } ]
}
```

Un caz / one case:

| Câmp / Field | Tip | RO | EN |
|---|---|---|---|
| `id` | text | ex. `bio06-009`, unic în toată banca | unique across the whole bank |
| `subtema` | text | una din `subteme` | one of the chapter's `subteme` |
| `tip` | text | `simplu` (complement simplu, 1 din 5), `grupat` (complement grupat, cheia UMF), `calcul` (chimie, 1 din 5, numeric) | single / grouped (UMF key) / numeric |
| `dificultate` | 1–3 | 1 ușor, 2 mediu, 3 greu | easy / medium / hard |
| `format` | text | unul din cele 7 formate (vezi §3) | one of 7 formats (see §3) |
| `pacient` | text | cine vine la cabinet (Monica, Doamna Simona, Vlad, alții; niciodată rude ale Mariei) | the patient |
| `plangere` | text | plângerea, în cuvinte de zi cu zi: un simptom sau o pățanie, niciodată doar o întrebare de teorie; nu dă răspunsul | a symptom or mishap in everyday words, never just a theory question; never names the answer |
| `indicii` | listă | pași de examinare `{"unealta","text"}`: la biologie 1–2 (Maria trebuie să caute), la chimie 0–2 | examination steps: 1–2 in biology, 0–2 in chemistry |
| `investigatii` | listă / null | doar la `alege_investigatia`: 3 × `{"unealta","text","util"}`, exact 1 `util: true` | only for that format: 3 options, exactly one useful |
| `document` | obiect / null | doar la chimie, la `dosarul_pacientului`: `{"tip","text"}`. La biologie e mereu null: buletinul sau fișa pacientului apare abia ca rezultat al unei unelte | chemistry only; in biology the patient's paper appears only as a tool result |
| `enunt` | text | întrebarea | the question |
| `variante` | obiect | `A`–`E`, 5 variante distincte; la `grupat` e cheia fixă A–E de mai sus | 5 distinct options; for `grupat` the fixed A–E key |
| `afirmatii` | obiect | doar la `grupat`: `"1"`–`"4"`, cele patru afirmații | only for `grupat`: the four statements |
| `afirmatii_corecte` | listă | doar la `grupat`: numerele afirmațiilor adevărate, ex. `[2, 4]`; Muffy le poate arăta în explicație | only for `grupat`: which statements are true |
| `corecte` | listă | mereu o singură literă, ex. `["D"]` | always exactly one letter |
| `explicatie_muffy` | text | 2–4 propoziții calde: de ce e corect și de ce greșeala tentantă e greșită; nu pomenește litere | 2–4 warm sentences; never mentions letters |
| `pagina` | număr | pagina din manual | textbook page |
| `pachet` | număr | 1, 2, 3… pachetul de 10 din care face parte cazul (vezi §4b) | the pack of 10 this case belongs to |

Unelte / tools (`unealta`): `stetoscop`, `termometru`, `intrebare`, `lupa`, `analize`, `microscop`, `laborator`.

---

## 3. Cele 7 formate / The 7 formats

| `format` | RO | EN | Examinare |
|---|---|---|---|
| `consultatie_rapida` | plângere + exact 1 indiciu, apoi întrebarea | complaint + exactly 1 clue | 1 |
| `alege_investigatia` | Maria alege 1 din 3 investigații; una singură e utilă; alegerea greșită primește un indiciu blând de la Muffy, fără penalizare | pick 1 of 3 tests; a wrong pick gets a gentle hint, no penalty | 1 aleasă |
| `dosarul_pacientului` | pacientul aduce un document (`document`); fără examinare | patient brings a document; no examination | 0 |
| `intrebarea_pacientului` | pacient curios: „de ce...?” | curious patient asks “why…?” | 0–1 |
| `muffy_a_gresit` | Muffy spune ceva cu greșeli; Maria alege afirmațiile corecte / greșite | Muffy's explanation contains mistakes; pick the right/wrong statements | 0–1 |
| `pune_in_ordine` | variantele sunt succesiuni (ex. `2 – 3 – 1`) | options are sequences | 0–1 |
| `laboratorul` | sarcină de laborator / calcul (mai ales chimie) | lab task / calculation (mostly chemistry) | 0–2 |

La chimie predomină `dosarul_pacientului`, `intrebarea_pacientului`, `pune_in_ordine` și `laboratorul`; toate cele 7 apar în fiecare capitol.
Chemistry mostly uses those four formats, but all 7 appear in every chapter.

**Biologia (clinica) folosește doar 4 formate:** `consultatie_rapida`, `alege_investigatia`, `dosarul_pacientului` (la biologie: pacientul *povestește*, unealta `intrebare`, fără document) și `laboratorul`. Formatul se alege după unealta primului indiciu (lupă / stetoscop / termometru → rapidă, întrebare → dosar, microscop / analize → laborator). `intrebarea_pacientului`, `muffy_a_gresit` și `pune_in_ordine` nu se folosesc la biologie, pentru că duc la lecții recitate, nu la consultații.
Biology (the clinic) uses only those 4 formats; the other three led to recited lessons instead of real visits.

**Standardul „Doamna Rodica” (biologie):** fiecare pacient vine pentru că ceva nu e în regulă cu **propriul** corp și vrea să fie ajutat (ex. „Mi s-au umflat încheieturile degetelor și mă dor când cos.”). Întrebarea e despre problema acelui om: cauza, ce e afectat sau ce trebuie făcut. Interzis: povești despre alt pacient / un coleg / o rudă, pacienți care vin după explicații („am uitat ce mi-a explicat doctorul”), întrebări despre manual, clasificări, definiții sau denumiri, Muffy care recită lecția. `verifica.py` respinge aceste tipare.
The "Doamna Rodica" standard: every patient comes with a problem in their own body and wants it fixed; the question is about that problem. No third-person stories, no lecture-seeking patients, no textbook/classification/definition questions.

---

## 4. Reguli anti-tipar (pentru joc) / Anti-pattern rules (for the game)

Scopul: Maria să nu observe niciun tipar. / Goal: Maria should never notice a pattern.

1. **Amestecă ordinea variantelor la afișare.** Literele salvate (`corecte`) sunt doar pentru verificare; jocul le remapează după amestecare. (La `pune_in_ordine` se amestecă doar ordinea variantelor, nu numerele din interior. La `grupat` **nu** se amestecă nimic: afirmațiile 1–4 și cheia A–E rămân în ordinea din fișier, ca la examen; literele sunt deja echilibrate la construire.)
   **Shuffle options at display time**; remap `corecte` after shuffling.
2. **Intercalează capitolele și subtemele:** aceeași subtemă niciodată de două ori la rând; același capitol de cel mult două ori la rând (când se joacă amestecat).
   **Interleave** chapters and subtopics: never the same subtopic twice in a row; the same chapter at most twice in a row.
3. **Niciodată același `format` de două ori la rând.** / Never the same format twice in a row.
4. **Același pacient cel mult o dată pe zi.** / The same patient at most once per day.
5. **Amestecă `tip` și `dificultate`** (să nu vină trei grele sau trei „grupat” la rând). / Mix type and difficulty.
6. **Cazurile vin doar din pachetele deblocate**, întâi cele nevăzute; nu repeta un caz până nu s-au văzut toate cazurile deblocate. / Cases come only from unlocked packs, unseen ones first.
7. **Cazurile greșite din prima revin mai târziu ca „control”** (recapitulare), printre cele noi. / Cases missed on the first try come back later as a "control" review.
8. **Randomizare cu seed pe zi** (ex. data + `chapter_id`), ca un reload să nu reamestece cazurile zilei. / Seed randomness per day so a reload does not reshuffle.
9. **Consultații variate, nu un ritual.** Nu există o rutină fixă de examinare (temperatură, apoi stetoscop, apoi…). Un caz are cel mult 3 investigații, iar aproape jumătate n-au niciuna: Maria citește un dosar, răspunde la o întrebare, prinde greșeala lui Muffy și așa mai departe. La `alege_investigatia`, cele două variante greșite sunt verosimile pentru acel pacient, dar nu răspund la întrebare. Afișează investigațiile în ordine amestecată. Formatul `alege_investigatia` să nu apară mai des de o dată la ~5 cazuri. `verifica.py` cere unelte diferite în același caz, nicio variantă greșită copiată identic și termometrul ca variantă greșită cel mult o dată pe capitol.
   **Varied consultations, not a ritual:** at most 3 checks per case, and about half of the cases have none. Wrong checks are plausible for that patient. Show `alege_investigatia` at most about once every 5 cases.
10. Fără pierdere, fără pedeapsă: o greșeală înseamnă doar că acel caz nu urcă în contor; Muffy explică blând. / No losing, no punishment.

Literele corecte sunt deja echilibrate și în fișiere, ca să nu existe o „literă preferată” nici înainte de amestecare:
- **o singură variantă (simplu, calcul):** în fiecare capitol fiecare literă A–E e corectă de același număr de ori (diferență de cel mult 1), în ordine întâmplătoare, fără aceeași literă de 3 ori la rând și fără „scări” (A B C D, E D C B...). Pe tot setul: A=96 B=97 C=96 D=97 E=97.
- **grupat:** litera vine din câte afirmații sunt adevărate (A = 1, 2, 3; B = 1, 3; C = 2, 4; D = doar 4; E = toate sau niciuna), deci nu se poate amesteca; se pot alege doar B sau C când sunt două adevărate. Acum: A=84 B=43 C=39 D=8 E=18. D și E devin mai dese doar rescriind afirmații.
Correct letters are already balanced in every chapter.

---

## 4b. Pachete de câte 10 / Packs of 10

- Fiecare capitol e împărțit în pachete de **10 cazuri** (câmpul `pachet`); doar ultimul poate fi mai mic. La început e deblocat doar pachetul 1.
- **Pachetul 1 e cel blând**: mai ales dificultate 1–2, cel mult un caz greu, și atinge cât mai multe subteme ale capitolului. Pachetele următoare merg mai în profunzime și devin treptat mai grele.
- Fiecare pachet e amestecat de unul singur: același format de cel mult 3 ori (la biologie 4, fiindcă are doar 4 formate) (`alege_investigatia` de cel mult 2), aceeași subtemă de cel mult 3 ori, același pacient de cel mult 2 ori, litere corecte echilibrate.
- **Un pachet e terminat** când toate cele 10 cazuri au fost rezolvate corect măcar o dată (a doua încercare, cu ajutorul lui Muffy, e în regulă). Atunci se deblochează următorul pachet al capitolului.
- **Contorul** = cazuri corecte din prima / cazuri deblocate. Exemplu: termină pachetul 1 cu 7 din prima → `7/10`; se deblochează pachetul 2 → `7/20`. Cazurile greșite din prima nu urcă contorul și revin mai târziu ca „control”.
- În pachet, ordinea e aleatorie la afișare (seed pe zi), iar pachetele din capitole diferite se intercalează (regulile din §4 rămân valabile).
- Pachetele le calculează `construieste.py` automat, determinist; `verifica.py` controlează mărimea și amestecul fiecărui pachet. La o nouă construire, cazurile existente își păstrează pachetul (citit din JSON-ul vechi), iar cele noi umplu locurile libere; un caz vechi se mută doar dacă altfel s-ar încălca o regulă. / Existing cases keep their pack on rebuild; new ones fill the free slots.

Each chapter is split into packs of 10 (`pachet`); only pack 1 is unlocked at first. Pack 1 is the gentle core across the main subtopics; later packs go deeper and harder. A pack is done when all 10 have been answered correctly at least once (retries with Muffy's help count); then the next one unlocks. The counter is first-try correct / unlocked (e.g. `7/10` → `7/20`); missed cases come back later as a review "control". Order inside a pack is shuffled with a daily seed, and chapters still interleave.
---

## 5. Cum se editează / How to edit

Cazurile se scriu în `surse/*.txt` (un fișier pe capitol), apoi se construiesc JSON-urile:
Cases are written in `surse/*.txt`, then built into JSON:

```
python construieste.py   # surse/*.txt -> *.json (echilibrează literele corecte)
python verifica.py       # verifică toate fișierele; iese cu cod 1 la erori
```

Formatul sursei / source format:

```
@chapter bio_06_digestia_si_absorbtia
@materie biologie
@titlu Digestia și absorbția
@pagini 74-83
@prefix bio06

## Subtemă
? S 2 p75 I          tip (S=complement simplu, K=complement grupat, C=calcul), dificultate, pagină, cod format
@ Pacient
» „Plângerea pacientului.”
! unealta | indiciu                     (R: exact 1; Q/G/O: 0–1; L: 0–2)
!+ unealta | investigația utilă          (doar format I: 3 rânduri, exact unul cu +)
!- unealta | investigație neutilă
& tip document | textul documentului     (doar și obligatoriu la format D)
Enunțul întrebării
+ variantă corectă
- variantă greșită                       (S/C: exact 5 variante, una cu +; K: exact 4 afirmații,
                                          oricâte cu +; scriptul le pune pe 1–4 și calculează litera)
= Explicația lui Muffy.
```

Coduri format: `R` consultatie_rapida, `I` alege_investigatia, `D` dosarul_pacientului, `Q` intrebarea_pacientului, `G` muffy_a_gresit, `O` pune_in_ordine, `L` laboratorul.

`verifica.py` controlează / checks: câmpurile obligatorii, 5 variante distincte, exact o literă corectă, la `grupat` 4 afirmații și litera potrivită cu cheia UMF, formatul și numărul de indicii, regula investigațiilor și a documentului, uneltele permise, id-uri unice, pachetele de 10 și amestecul din fiecare pachet, varietatea investigațiilor, minimul de cazuri pe capitol (biologie 40, sistemul nervos și analizatorii 60, chimie 35) și echilibrul literelor (la o variantă: fiecare literă ±1 pe capitol, 17–23% pe tot setul, fără 3 la rând sau scări; la grupat doar avertisment).

Toate valorile numerice din problemele de calcul au fost calculate cu scripturi Python, nu de mână.
All numeric answers were computed with Python scripts, not by hand.
