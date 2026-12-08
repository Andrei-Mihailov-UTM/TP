# Lucrare practică Nr. 10

Andrei Mihailov, SI-262

## SCOPUL ȘI ORGANIZAREA LUCRĂRII

În această lucrare am folosit funcții și excepții pentru analiza unui jurnal SSH. Partea A extrage încercările nereușite de autentificare și le numără pe adrese IP. Partea B aplică un prag reglabil și afișează adresele suspecte, sub formă de rezumat sau raport JSON. Am reunit ambele părți în același proiect.

Am lucrat cu fișierul auth.log din start_S10.zip. Cele 19 rânduri includ 15 eșecuri, două autentificări reușite, o sesiune cron și un rând fără structură. Fișierul original este păstrat în arsenal/aparare/start, fără modificări.

Am separat citirea și prelucrarea datelor de afișare. esec întoarce un tuplu sau None, citeste_esecuri întoarce o listă de dicționare, pe_ip întoarce un Counter, iar suspecti întoarce o listă de perechi. Rezultatele trec dintr-o funcție în alta prin return.

```text
esec(linie) -> (user, ip) sau None
citeste_esecuri(cale) -> lista de fișe
pe_ip(esecuri) -> numărătoare pe IP
suspecti(counts, prag=10) -> lista suspecților
```

Rezultatul principal este de 13 eșecuri pentru 203.0.113.9 și două pentru 198.51.100.7. La pragul implicit 10 este selectată numai prima adresă. Cu pragul 2 sunt selectate ambele adrese.

Am executat programele la 8 decembrie 2026, cu Python 3.12.16. Cele două teste cerute și cele opt teste suplimentare au trecut. Fișa solicită predarea prin Git, fără capturi de ecran; comenzile, ieșirile reale și codurile de terminare sunt păstrate în folderul rezultate.

## PARTEA A  EXTRAGEREA ȘI CITIREA EȘECURILOR

La A1 am folosit expresia regulată din fișă. Grupul opțional invalid user permite citirea atât a unui utilizator existent, cât și a unui nume inexistent. search caută fragmentul oriunde în linie, după data și informațiile despre serviciul SSH.

```text
def esec(linie):
    m = TIPAR.search(linie)
    if m is None:
        return None
    return m.group(1), m.group(2)
```

None arată că rândul nu conține un eșec recunoscut de tipar. Nu este o excepție. Apelantul verifică rezultatul și continuă parcurgerea, inclusiv după linia stricată din fișier.

```text
('root', '203.0.113.9')
None
```

La A2, citeste_esecuri deschide fișierul cu codarea UTF-8 și construiește lista de fișe. Lista este locală și se creează din nou la fiecare apel. Blocul with închide fișierul după parcurgere.

```text
try:
    fisier = open(cale, encoding="utf-8")
except FileNotFoundError:
    print("nu gasesc", cale, file=sys.stderr)
    return esecuri
with fisier:
    for linie in fisier:
        rezultat = esec(linie)
        if rezultat is not None:
            esecuri.append({"user": rezultat[0],
                            "ip": rezultat[1]})
return esecuri
```

Am păstrat comportamentul cerut pentru fișierul lipsă: mesaj clar și listă goală, fără traceback. Mesajul merge pe stderr, ca să nu se amestece cu JSON-ul de pe stdout. O listă goală după acest mesaj nu demonstrează că jurnalul a fost analizat și nu conține atacuri.

```text
esecuri: 15
```

## PARTEA A  NUMĂRAREA ȘI REZUMATUL

La A3, pe_ip folosește Counter pentru adresele din lista de eșecuri. Funcția întoarce numărătoarea, fără afișare. most_common ordonează perechile descrescător după numărul încercărilor.

```text
def pe_ip(esecuri):
    return Counter(e["ip"] for e in esecuri)
```

La A4, main citește calea jurnalului cu argparse și leagă funcțiile. Am mutat probele intermediare în demonstratie.py. Importul modulelor nu afișează rezultate și nu citește fișiere, deoarece main este apelată numai la rularea directă.

```text
esecuri = citeste_esecuri(argumente.log)
print("Esecuri de autentificare:", len(esecuri))
for ip, n in pe_ip(esecuri).most_common():
    print(f"  {ip}: {n}")

if __name__ == "__main__":
    main()
```

```text
python -m arsenal.aparare.parse_auth arsenal/aparare/start/auth.log

Esecuri de autentificare: 15
  203.0.113.9: 13
  198.51.100.7: 2
```

Rândul stricat este înaintea ultimului eșec. Obținerea celor 13 încercări pentru prima adresă confirmă că parcurgerea continuă după el. Autentificările Accepted și sesiunea cron nu sunt incluse în numărătoare.

Tiparul urmărește forma mesajului, conform fișei. Nu verifică dacă textul adresei este un IP valid și nu analizează toate formatele posibile ale jurnalelor SSH. Aceste verificări nu sunt necesare pentru datele furnizate.

## PARTEA B  PRAGUL ȘI VALIDAREA

La B1, suspecti primește numărătoarea și un prag cu valoarea implicită 10. Selectez perechile cu n >= prag și le sortez descrescător. Egalitatea este inclusă: o adresă cu exact zece încercări trebuie să apară la pragul zece.

```text
def suspecti(counts, prag=10):
    if prag < 1:
        raise ValueError(
            f"prag invalid: {prag} (cel putin 1)")
    rezultat = [(ip, n) for ip, n in counts.items()
                if n >= prag]
    rezultat.sort(key=lambda element: element[1], reverse=True)
    return rezultat
```

```text
suspecti(c)
[('203.0.113.9', 13)]

suspecti(c, prag=2)
[('203.0.113.9', 13), ('198.51.100.7', 2)]
```

La B2 am apelat funcția cu pragul zero. Ea ridică ValueError înaintea filtrării, chiar dacă dicționarul este gol. Procesul se încheie cu codul 1; acesta este rezultatul așteptat al verificării, nu un test eșuat.

```text
python -c "from arsenal.aparare.detector import suspecti; suspecti({}, 0)"

ValueError: prag invalid: 0 (cel putin 1)
```

Jurnalul B2_raise.txt păstrează traceback-ul complet. În raport am reprodus ultimul rând, cerut de fișă. În interfața din terminal prind ValueError și folosesc parser.error: pragul invalid este raportat fără traceback, cu codul 2.

Un prag mic poate include și greșeli obișnuite de autentificare. Eticheta BRUTE FORCE reprezintă regula exercițiului bazată pe numărul de eșecuri; nu dovedește că parola a fost ghicită sau că autentificarea a reușit.

## PARTEA B  INTERFAȚA ȘI RAPORTUL JSON

La B3, detector.py importă citeste_esecuri și pe_ip din parse_auth. Argumentul log este obligatoriu, --prag este convertit la int, iar --json activează afișarea structurată. Verific pragul înaintea citirii jurnalului.

```text
parser.add_argument("log")
parser.add_argument("--prag", type=int, default=10)
parser.add_argument("--json", action="store_true")
```

```text
python -m arsenal.aparare.detector arsenal/aparare/start/auth.log

Esecuri de autentificare: 15
  203.0.113.9: 13
  198.51.100.7: 2
Suspecti (prag 10):
  203.0.113.9  (13 incercari)  BRUTE FORCE
```

Cu --json, cheia esecuri păstrează lista celor 15 fișe, pe_ip păstrează numărătoarea, iar suspecti conține perechile selectate. json.dumps transformă tuplurile în liste JSON. Am folosit indent=2 pentru citire și ensure_ascii=False pentru păstrarea caracterelor.

```text
raport = {"esecuri": esecuri,
          "pe_ip": dict(adrese), "suspecti": sus}
print(json.dumps(raport, indent=2, ensure_ascii=False))
```

Raportul complet obținut prin execuție este salvat în rezultate/raport.json. Mai jos este un fragment cu numărătoarea și suspecții; lista fișelor este păstrată integral în fișier.

```text
"pe_ip": {
  "203.0.113.9": 13,
  "198.51.100.7": 2
},
"suspecti": [["203.0.113.9", 13]]
```

Am realizat și opționalul --top N, folosind most_common și un comprehension. El limitează numai numărătoarea afișată în pe_ip; lista eșecurilor și detecția folosesc toate datele. Astfel, --top 1 nu ascunde un suspect din lista de alerte. Valorile sub 1 sunt respinse.

## TESTELE ȘI VERIFICAREA REZULTATELOR

La B4 am păstrat două teste în test_detector.py, fără jurnal real. Primul construiește manual fișele, verifică numărătoarea și pragurile 10 și 2. Al doilea verifică excepția pentru pragul zero. Am inclus numărarea în primul test deoarece este cerută în descrierea sarcinii, deși scheletul o omite.

```text
assert counts == Counter({"a": 13, "b": 2})
assert suspecti(counts) == [("a", 13)]
assert suspecti(counts, prag=2) == [("a", 13), ("b", 2)]

with pytest.raises(ValueError, match="prag invalid: 0"):
    suspecti({}, 0)
```

```text
python -m pytest -q arsenal/aparare/test_detector.py
2 passed

python -m pytest -q arsenal/aparare
10 passed
```

Cele opt teste suplimentare verifică utilizatorii obișnuiți și invalid user, ignorarea liniilor incomplete, continuarea citirii, fișierul lipsă și cel gol, egalitatea cu pragul, sortarea și pragul negativ. Alte verificări acoperă importul fără afișare, JSON-ul, --top și argumentele invalide.

demonstratie.py a executat 12 comenzi și a comparat fiecare cod de terminare cu valoarea așteptată. Pentru JSON verifică și numărul fișelor, numărătoarea pe IP și lista suspecților. În jurnale sunt separate stdout și stderr; executii.json păstrează comenzile și codurile.

Rularea cu un fișier lipsă afișează nu gasesc și apoi zero eșecuri, conform funcției din schelet. Codul rămâne 0 pentru această situație. Am documentat acest comportament ca să nu fie confundat cu o analiză reușită a unui jurnal gol.

Nu am realizat opționalele pentru fereastra de timp și analiza unui jurnal Linux real. Detecția din această lucrare numără întregul fișier furnizat; nu măsoară densitatea încercărilor într-un interval și nu presupune existența unei mașini Linux de laborator.

## RULARE ȘI CONCLUZII

Comenzile se execută din Laborator10, directorul care conține arsenal. Această organizare urmează lucrările precedente din repository. Pornirea prin -m permite importul între module fără modificarea căii Python.

```text
python -m pip install -r requirements-dev.txt
python demonstratie.py
python -m arsenal.aparare.parse_auth arsenal/aparare/start/auth.log
python -m arsenal.aparare.detector arsenal/aparare/start/auth.log
python -m pytest -q arsenal/aparare
```

Programul folosește numai biblioteca standard, iar pytest este necesar pentru teste. Folderul start conține jurnalul inițial; rezultate conține execuțiile și raportul JSON. README.txt explică rularea și opțiunile. Fișierele temporare și cache-urile nu fac parte din livrabil.

În urma realizării lucrării am folosit return pentru a lega parsarea, numărarea și filtrarea într-un program reutilizabil. Am tratat fișierul lipsă cu FileNotFoundError și am respins pragurile sub 1 prin ValueError. Rândul stricat nu a oprit analiza.

Am obținut 15 eșecuri, dintre care 13 provin de la aceeași adresă. Pragul implicit a selectat această adresă, iar pragul 2 le-a selectat pe ambele. Cele 10 teste au confirmat comportamentul funcțiilor și al interfeței din terminal.

Materiale consultate

1. Marius Dumitrașcu, Sesiunea 10. Funcții și excepții: prezentarea și suportul de curs furnizate.

2. Laboratorul 10. Funcții și excepții: fișa cu sarcinile A1-A4 și B1-B4.

3. start_S10.zip: jurnalul auth.log utilizat ca date de intrare.

4. exemplu 10.pdf: exemplul de raport furnizat, folosit ca reper metodologic.
