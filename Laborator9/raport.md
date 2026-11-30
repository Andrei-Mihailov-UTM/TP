# Lucrarea practică 9

Andrei Mihailov, SI-262


## Scopul și organizarea lucrării

În această lucrare am folosit liste, tupluri, mulțimi și dicționare pentru analiza unor capturi Linux. Partea A citește fișierele SUID, regulile sudo și sarcinile cron, apoi construiește un raport JSON. Partea B compară fișierele SUID cu o bază de referință și selectează căile noi. Am reunit ambele părți în același proiect și în acest raport.

Am lucrat cu cele patru fișiere din start_S09.zip. Programul citește aceste date text și nu execută comenzile descrise în ele. Fișierele originale sunt păstrate în arsenal/privesc/start, fără modificări.

| Colecție | Utilizare în proiect |
| --- | --- |
| Listă | Liniile citite și constatările din fiecare categorie. |
| Tuplu | Perechea utilizator și drept întoarsă de desparte_regula. |
| Mulțime | Căile unice, utilizatorii implicați și diferența față de bază. |
| Dicționar | Fișa unei constatări și raportul grupat pe categorii. |

Rezultatul principal: cele 14 rânduri SUID devin 13 căi distincte, dintre care patru sunt marcate cu risc mare. Raportul mai conține trei reguli sudo, două cu risc mare, și trei sarcini cron. Față de cele nouă căi din baza curată apar patru căi noi.

Am executat programul cu Python 3.12.14 la 1 decembrie 2026. Testul cerut la B4 și cele opt teste suplimentare au trecut. Fișa solicită rezultate text, fără capturi de ecran; comenzile, ieșirile și codurile de terminare sunt păstrate în folderul rezultate.


## Partea A  Citirea și clasificarea SUID

Funcția citeste_linii citește textul UTF-8, aplică strip și elimină liniile goale sau comentariile. Rezultatul rămâne o listă: ordinea și dublurile se păstrează. În fișierul primit, /usr/bin/passwd apare de două ori.

```text
with open(cale, encoding="utf-8") as fisier:
    linii = [linie.strip() for linie in fisier]
return [linie for linie in linii
        if linie and not linie.startswith("#")]
```

Funcția nume folosește rsplit("/", 1)[-1]. Separarea explicită după / permite analizarea căilor Linux și atunci când programul rulează în Windows. Mulțimea numelor elimină repetările.

```text
nume_unice = {nume(cale) for cale in cai}

linii SUID: 14
SUID distincte: 13
```

Pentru constatări, elimin dublurile după calea completă, apoi sortez. Două fișiere cu același nume, dar aflate în directoare diferite, rămân două constatări. Fiecare dicționar conține cale, nume și risc.

```text
cai = sorted(set(citeste_linii(cale)))
return [{"cale": cale, "nume": nume(cale),
         "risc": "mare" if nume(cale) in GTFO else "normal"}
        for cale in cai]
```

GTFO este mulțimea de nume dată în fișă. Apartenența la ea stabilește eticheta „mare” în acest exercițiu. Nu am testat exploatarea binarelor; clasificarea este o regulă de triere a capturilor.

```text
13 SUID, 4 cu risc mare
['cp', 'find', 'nmap', 'vim.basic']
```


## Partea A  Reguli sudo și sarcini cron

În sudo.txt separ fiecare linie numai la primul delimitator „ : ”. Astfel, două puncte din NOPASSWD: rămân în dreptul citit. Funcția desparte_regula întoarce un tuplu, pe care îl despachetez în utilizator și drept.

```text
def desparte_regula(linie):
    utilizator, drept = linie.split(" : ", 1)
    return utilizator.strip(), drept.strip()

utilizator, drept = desparte_regula(linie)
```

| Utilizator | Drept | Risc |
| --- | --- | --- |
| ana | (ALL) NOPASSWD: /usr/bin/vim.basic | mare |
| ana | (ALL) /usr/bin/apt | normal |
| www-data | (root) NOPASSWD: /usr/bin/find | mare |

Conform cerinței, verific prezența textului NOPASSWD în drept. Această regulă nu încearcă să interpreteze toate variantele posibile ale configurației sudo; lucrează cu formatul capturilor furnizate.

Fișierul cron conține cinci câmpuri de timp, apoi utilizatorul la indexul 5 și comanda de la indexul 6. Am urmat datele și indicii din schelet; formularea din fișă despre șase câmpuri de program nu corespunde probei. split() tratează atât spațiile, cât și taburile.

```text
campuri = linie.split()
utilizator = campuri[5]
comanda = " ".join(campuri[6:])
```

| Utilizator | Comandă |
| --- | --- |
| root | cd / && run-parts --report /etc/cron.hourly |
| root | /opt/backup/run.sh |
| www-data | /home/www-data/clean.sh |

Fișele cron au numai user și comanda. În rezumat, get("risc") permite verificarea lor fără KeyError. Cele zero constatări cron cu risc mare înseamnă că nu există această etichetă în model, nu că sarcinile au fost demonstrate ca sigure.


## Partea A  Raportul și interfața din terminal

enumereaza întoarce un dicționar cu cheile suid, sudo și cron. Fiecare valoare este o listă de dicționare. Parcurg raportul cu items și calculez numărul constatărilor marcate cu risc mare. Utilizatorii sunt reuniunea mulțimilor din sudo și cron, apoi sunt sortați pentru afișare.

```text
utilizatori = ({c["user"] for c in raport["sudo"]}
               | {c["user"] for c in raport["cron"]})
```

```text
python -m arsenal.privesc.enum arsenal/privesc/start

suid: 13 gasite, 4 cu risc mare
sudo: 3 gasite, 2 cu risc mare
cron: 3 gasite, 0 cu risc mare
utilizatori implicati: ana, root, www-data
Raport salvat in enum.json
```

Raportul implicit se salvează în arsenal/privesc/enum.json, lângă modul, pentru a respecta locația cerută în lista de livrabile. Scheletul simplificat din fișă scrie în directorul curent; am făcut destinația explicită. Opțiunea --iesire permite alegerea unei alte căi.

Cu --json, programul afișează numai JSON pe stdout și se încheie fără salvarea fișierului. Astfel, ieșirea poate fi citită direct de un alt program. Am verificat că JSON-ul afișat reprezintă aceeași structură ca fișierul salvat.

```text
python -m arsenal.privesc.enum arsenal/privesc/start --json

Exemplu de constatare SUID din raport:
{
  "cale": "/bin/cp",
  "nume": "cp",
  "risc": "mare"
}
```

json.dump scrie structura într-un fișier, iar json.dumps produce textul pentru afișare. Folosesc indent=2 pentru citire și ensure_ascii=False pentru păstrarea diacriticelor. Fișierul complet conține toate cele 19 constatări.


## Partea B  Diferența față de baza curată

În diferenta.py reutilizez citeste_linii, nume și GTFO din modulul enum. Funcția cai transformă liniile într-o mulțime. În acest fel, dublura din suid.txt nu schimbă comparația.

```text
baza = cai(director / "baza_suid.txt")
acum = cai(director / "suid.txt")
noi = acum - baza
```

Ordinea operanzilor contează: acum - baza păstrează numai căile apărute. baza - acum ar indica disparițiile. Sortarea este aplicată la afișare, deoarece mulțimea nu oferă o ordine stabilă a elementelor.

```text
risc = {nume(cale): "mare" if nume(cale) in GTFO else "normal"
        for cale in sorted(noi)}
periculoase = [cale for cale in sorted(noi)
              if nume(cale) in GTFO]
```

Dicționarul de risc folosește numele binarului drept cheie, conform cerinței. Lista periculoaselor păstrează căile complete. În proba primită, toate cele patru căi noi au nume incluse în GTFO.

```text
python -m arsenal.privesc.diferenta arsenal/privesc/start

baza: 9  acum: 13
4 SUID noi fata de sistemul curat
  /bin/cp
  /usr/bin/find
  /usr/bin/nmap
  /usr/bin/vim.basic
periculoase NOI:
["/bin/cp", "/usr/bin/find", "/usr/bin/nmap",
 "/usr/bin/vim.basic"]
```

Lista finală este împărțită aici pe rânduri pentru lizibilitate; jurnalul B1_B3_rezumat.txt păstrează ieșirea exactă a programului. Am inclus și --json în diferenta.py, pentru salvarea rezultatului structurat în rezultate/B1_B3_json.json.


## Testele și funcțiile suplimentare

Testul de la B4 folosește date scrise de mână și verifică funcția compara folosită de program. Am inclus un binar periculos deja prezent în bază, unul nou periculos și unul nou normal. Astfel, testul prinde și greșeala de a raporta ca nou un fișier periculos vechi.

```text
baza = {"/usr/bin/passwd", "/usr/bin/find"}
acum = baza | {"/bin/cp", "/opt/unealta"}
raport = compara(baza, acum)
assert raport["noi"] == ["/bin/cp", "/opt/unealta"]
assert raport["periculoase"] == ["/bin/cp"]
```

```text
python -m pytest -q arsenal/privesc/test_diferenta.py
1 passed

python -m pytest -q arsenal/privesc
9 passed in 0.65s
```

Testele suplimentare verifică eliminarea comentariilor, păstrarea dublurilor la citire, deduplicarea după cale, separatorul sudo, taburile și comenzile cron, filtrarea, JSON-ul curat și eroarea la fișiere lipsă. O linie cron incompletă produce ValueError; din terminal, erorile de citire sunt afișate clar, cu codul 2.

Am realizat opționalul --risc mare printr-un dicționar de liste filtrate. Rezultatul păstrează categoriile și conține 4 SUID, 2 reguli sudo și 0 sarcini cron. Folosind împreună --risc mare și --json, raportul complet salvat anterior rămâne neschimbat.

```text
return {categorie: [c for c in lista
                    if c.get("risc") == risc]
        for categorie, lista in raport.items()}
```

Pentru gruparea după risc folosesc setdefault(risc, []).append(denumire). Funcția întoarce șase denumiri în grupa mare și treisprezece în grupa normal. Repetările sunt păstrate, deoarece fiecare denumire corespunde unei constatări. Opționalul pe o mașină Linux reală nu a fost executat, nefiind furnizată o mașină virtuală de laborator.


## Rulare și concluzii

Comenzile se execută din folderul proiectului, care conține arsenal. Pornirea prin -m rezolvă importurile dintre module. Programul folosește numai biblioteca standard; pytest este necesar doar pentru teste.

```text
python -m pip install -r requirements-dev.txt
python demonstratie.py
python -m arsenal.privesc.enum arsenal/privesc/start
python -m arsenal.privesc.diferenta arsenal/privesc/start
python -m pytest -q arsenal/privesc
```

Folderul start conține datele inițiale. enum.json este raportul complet generat. Folderul rezultate păstrează jurnalele, variantele JSON și lista execuțiilor. README.txt explică argumentele și destinația fișierelor. Codul și testele folosesc denumiri românești, iar cheile user, drept și comanda respectă formatul cerut.

Am observat că alegerea colecției determină comportamentul programului. Lista păstrează cele 14 rânduri citite, în timp ce mulțimea elimină dublura. Dicționarele păstrează câmpurile fiecărei constatări și permit gruparea pe categorii. Tuplul face explicită perechea utilizator și drept, iar comprehensions exprimă filtrările fără bucle lungi.

Comparația cu baza de referință restrânge analiza la patru căi noi. Această diferență este mai utilă decât simpla enumerare a tuturor fișierelor, deoarece arată ce s-a schimbat. Etichetele de risc sunt cele definite pentru exercițiu; programul nu verifică permisiuni reale și nu demonstrează obținerea privilegiilor root.

Materiale consultate

1. Marius Dumitrașcu, Sesiunea 9. Colecții: liste, tupluri, mulțimi, dicționare — prezentarea de curs și suportul de curs furnizate.

2. Laboratorul 9. Colecții: liste, tupluri, mulțimi, dicționare — fișa de laborator furnizată.

3. Arhiva start_S09.zip — cele patru capturi text utilizate drept date de intrare.
