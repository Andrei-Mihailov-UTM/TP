# Lucrare practică Nr. 11

Andrei Mihailov, SI-262

## SCOPUL ȘI ORGANIZAREA LUCRĂRII

În această lucrare am modelat procesele și evenimentele Windows prin clase Python. Partea A definește clasele Proces și Eveniment, fiecare cu datele și metoda e_suspect. Partea B folosește clasa Inventar pentru încărcarea proceselor, gruparea lor pe utilizatori și generarea unui raport de alarme.

Am lucrat cu procese.json și evenimente.json din start_S11.zip. Fișierele conțin capturi de laborator și sunt păstrate fără modificări în arsenal/windows/start. Programul le citește și le analizează; nu pornește procesele și nu execută mesajele din jurnal.

```text
Proces: pid, nume, user, cale
Eveniment: id, nivel, sursa, cont, mesaj
Inventar: lista de obiecte Proces
```

Datele sunt transformate din dicționare JSON în obiecte. Metodele lucrează cu propriile câmpuri prin self, iar asdict transformă obiectele selectate înapoi în dicționare pentru raport. Am păstrat numele claselor și metodelor din fișă.

Rezultatul principal este de 7 procese, dintre care două suspecte, și 8 evenimente, dintre care cinci de alarmă. Procesele selectate sunt update.exe din Temp și svch0st.exe din Roaming. Evenimentele selectate au ID-urile 4625, 7045 și 1102.

Am executat lucrarea la 8 decembrie 2026, cu Python 3.12.16. Cele două teste de la B4 și cele zece teste suplimentare au trecut. Am realizat și cele trei opționale: explicațiile evenimentelor, scorul inventarului și citirea unui export real de procese.

Fișa solicită predarea prin Git, fără capturi de ecran. Comenzile, ieșirile și codurile de terminare sunt păstrate în rezultate. Exportul personal complet rămâne local; raportul include numai numerele obținute prin analiza lui.

## PARTEA A  CLASELE PROCES ȘI EVENIMENT

La A1 am declarat Proces ca dataclass, cu cele patru câmpuri cerute. Decoratorul generează __init__, __repr__ și __eq__. Pot crea un obiect prin Proces(...) și pot citi câmpurile cu punct, de exemplu p.pid și p.nume.

```text
@dataclass
class Proces:
    pid: int
    nume: str
    user: str
    cale: str
```

Proba de la A1 a afișat 3120 update.exe și reprezentarea obiectului cu toate câmpurile. Backslash-urile sunt dublate în reprezentarea șirului, dar calea memorată conține separatorii Windows obișnuiți.

La A2, metoda e_suspect verifică dacă în propria cale apare un director Temp sau Roaming. self este obiectul pe care se apelează metoda. Am normalizat literele și separatorii numai pentru comparație, fără modificarea căii originale.

```text
def e_suspect(self):
    cale = self.cale.replace("/", "\\").lower()
    return any(fragment.lower() in cale
               for fragment in CAI_SUSPECTE)
```

Fragmentele din CAI_SUSPECTE au separatori la ambele capete. Astfel, Temporary nu este confundat cu Temp. Pentru update.exe din exemplu, metoda întoarce True; pentru svchost.exe din System32 întoarce False.

La A3, Eveniment păstrează id, nivel, sursa, cont și mesaj. Metoda sa verifică ID-ul sau nivelul critical. Condiția este o disjuncție: un ID necunoscut cu nivel critic este tot alarmă.

```text
SUSPECTE_ID = {4625, 1102, 7045}

def e_suspect(self):
    return (self.id in SUSPECTE_ID
            or self.nivel.lower() == "critical")
```

Tipurile scrise lângă câmpuri ajută la descrierea clasei, dar dataclass nu verifică automat valorile la rulare. Datele de intrare trebuie să respecte structura capturilor. Eticheta suspect indică regula exercițiului, nu confirmarea unui program malițios.

## ÎNCĂRCAREA JSON ȘI CLASA INVENTAR

La A4, procese_din_json citește lista de dicționare și construiește câte un Proces pentru fiecare element. Expresia Proces(**date) transmite valorile după numele câmpurilor. evenimente_din_json face aceeași operație pentru Eveniment.

```text
def procese_din_json(cale):
    with open(cale, encoding="utf-8-sig") as fisier:
        return [Proces(**date) for date in json.load(fisier)]
```

Am folosit utf-8-sig pentru a accepta atât fișierele UTF-8 furnizate, cât și un export cu BOM din Windows PowerShell. Lista păstrează ordinea și repetările: cele trei autentificări eșuate rămân trei evenimente distincte.

```text
procese: 7
suspecte: 2
evenimente: 8
alarma: 5
```

La B1, Inventar este o clasă care conține lista proceselor. Constructorul alternativ din_json primește clasa prin cls și întoarce un obiect nou. El reutilizează funcția de citire. __len__ permite apelul len(inv).

```text
@classmethod
def din_json(cls, cale):
    return cls(procese_din_json(cale))

def __len__(self):
    return len(self.procese)
```

La B2, suspecte întoarce obiectele pentru care p.e_suspect() este True. pe_user construiește un dicționar de liste, folosind setdefault. Listele conțin numele proceselor, conform cerinței, și păstrează eventualele nume repetate.

```text
def pe_user(self):
    grupe = {}
    for proces in self.procese:
        grupe.setdefault(proces.user, []).append(proces.nume)
    return grupe
```

În capturi, SYSTEM are System și svchost.exe. Utilizatorul ana are explorer.exe, chrome.exe, update.exe, powershell.exe și svch0st.exe. Metodele de interogare nu modifică lista inițială a inventarului.

## PARTEA B  REZUMATUL ȘI RAPORTUL JSON

La B3, main primește directorul capturilor și opțiunea --json. Încarcă inventarul și evenimentele, apoi selectează alarmele prin metodele obiectelor. Fără --json afișează totalurile și elementele selectate.

```text
python -m arsenal.windows.inventar arsenal/windows/start

Procese: 7 | suspecte: 2
  [3120] update.exe  (ana)
  [3890] svch0st.exe  (ana)
Evenimente: 8 | alarma: 5
```

În ieșirea completă sunt afișate și căile proceselor, nivelul, contul și mesajul fiecărui eveniment. Mai sus am prescurtat rezumatul pentru lizibilitate. Jurnalul B3_rezumat.txt păstrează toate rândurile exact cum au fost obținute.

```text
4625 [warning] administrator: An account failed to log on
4625 [warning] administrator: An account failed to log on
4625 [warning] administrator: An account failed to log on
7045 [warning] SYSTEM: A service was installed: WinUpdateSvc
1102 [critical] administrator: The audit log was cleared
```

Cu --json, asdict transformă numai obiectele selectate în dicționare. Raportul are două chei: procese_suspecte și evenimente_alarma. Pe stdout este afișat doar JSON, astfel încât rezultatul să poată fi citit de un alt program.

```text
raport = {
    "procese_suspecte": [asdict(p) for p in suspecte],
    "evenimente_alarma": [asdict(e) for e in alarma]
}
print(json.dumps(raport, indent=2, ensure_ascii=False))
```

Raportul complet este salvat de demonstratie.py în rezultate/raport.json. Pentru fișiere lipsă, JSON invalid sau câmpuri lipsă, interfața afișează o eroare pe stderr și se încheie cu codul 2. Aceste erori nu sunt prezentate ca un inventar gol analizat cu succes.

## TESTELE ȘI VERIFICAREA REZULTATELOR

La B4 am păstrat două teste în test_inventar.py: un proces din Temp este suspect, iar unul din Windows nu este suspect. Am adăugat comparații între obiecte în aceleași teste, deoarece titlul sarcinii menționează __eq__, deși scheletul verifică numai metoda e_suspect.

```text
p = Proces(1, "x.exe", "ana",
           r"C:\Users\ana\AppData\Local\Temp\x.exe")
assert p.e_suspect() is True
assert p == Proces(1, "x.exe", "ana", p.cale)
```

Două obiecte Proces cu aceleași câmpuri sunt egale, chiar dacă au fost create separat. Schimbarea PID-ului face comparația falsă. Această verificare folosește metoda generată de dataclass, fără o implementare proprie a lui __eq__.

```text
python -m pytest -q arsenal/windows/test_inventar.py
2 passed

python -m pytest -q arsenal/windows
12 passed
```

Cele zece teste suplimentare verifică Roaming și variantele de scriere a căii, condiția ID sau nivel critic, încărcarea obiectelor din JSON, BOM-ul, gruparea, filtrarea și inventarul gol. Verifică și independența listelor, scorul, explicațiile, erorile de citire, JSON-ul din terminal și importul fără afișare.

Pentru scor am inclus un eveniment 1102 cu nivel critical. El trebuie numărat o singură dată, chiar dacă îndeplinește ambele condiții. Dacă aceeași înregistrare apare de două ori în listă, este numărată de două ori, fiind două intrări în jurnal.

demonstratie.py a executat zece comenzi, inclusiv analiza exportului real. Fiecare cod de terminare a fost comparat cu valoarea așteptată. Pentru JSON au fost verificate PID-urile 3120 și 3890 și lista ID-urilor 4625, 4625, 4625, 7045, 1102.

Testele folosesc date scrise de mână și fișiere temporare. Rezultatele pe capturile profesorului și pe exportul real sunt obținute separat, prin execuții salvate. Fișierele de start au fost verificate să rămână identice cu cele din arhivă.

## OPȚIONALELE ȘI INVENTARUL REAL

Am adăugat metoda explica pe Eveniment. Pentru 4625 întoarce o explicație despre autentificarea eșuată și posibilitatea unui brute force la repetare. Pentru 1102 indică ștergerea jurnalului de audit, iar pentru 7045 instalarea unui serviciu. ID-urile necunoscute au un mesaj separat, inclusiv cazul nivelului critic.

Metoda scor de pe Inventar adună procesele suspecte și evenimentele de alarmă. Lista evenimentelor este primită ca argument, deoarece inventarul păstrează lista proceselor din schelet. Nu este necesară o a doua colecție globală.

```text
def scor(self, evenimente):
    return (len(self.suspecte())
            + sum(1 for e in evenimente if e.e_suspect()))

scor: 7
```

Pentru opționalul pe mașina reală, export_procese.ps1 folosește Get-Process -IncludeUserName și ConvertTo-Json. Înaintea exportului selectează și redenumește proprietățile ca pid, nume, user și cale. Exportul brut al tuturor proprietăților Get-Process nu are direct schema clasei Proces.

```text
.\export_procese.ps1
python analiza_locala.py local/procese.json

{
  "procese": 319,
  "suspecte_dupa_cale": 0,
  "fara_cale_disponibila": 169,
  "fara_user_disponibil": 169
}
```

Aceste valori provin din exportul executat la 8 decembrie 2026. Pentru 169 de procese nu au fost disponibile calea și utilizatorul; câmpurile au rămas șiruri goale. Cele zero procese selectate se referă la căile accesibile și nu confirmă siguranța întregului sistem.

Exportul personal complet nu este inclus în livrabil. Sunt păstrate numai rezultatele agregate, fără nume de conturi sau căi locale. Directorul local este exclus prin .gitignore. Nu am amestecat procesele reale cu evenimentele din captura profesorului.

## RULARE ȘI CONCLUZII

Proiectul este organizat în Laborator11, la fel ca lucrările precedente. Comenzile de mai jos se execută din acest director, care conține arsenal. Programul folosește biblioteca standard Python; pytest este necesar numai pentru teste.

```text
python -m pip install -r requirements-dev.txt
python -m arsenal.windows.inventar arsenal/windows/start
python -m arsenal.windows.inventar arsenal/windows/start --json
python -m pytest -q arsenal/windows
python demonstratie.py
```

Pentru repetarea opționalului real se rulează export_procese.ps1 în PowerShell, apoi python demonstratie.py --local local/procese.json. Fără --local, demonstrația verifică numai capturile și testele; nu repetă inventarul calculatorului. Numărul proceselor reale poate varia între execuții.

inventar.py conține clasele, funcțiile de încărcare și interfața din terminal. test_inventar.py și test_suplimentar.py conțin testele. Folderul rezultate păstrează jurnalele, raportul JSON și lista execuțiilor. README.txt explică rularea și limitele datelor.

În urma realizării lucrării am folosit dataclass pentru a ține datele și metodele în aceeași clasă. Am accesat câmpurile prin self, am încărcat obiecte din JSON și am reutilizat metodele lor în clasa Inventar. Comparațiile din teste folosesc __eq__ generat automat.

Pe capturile furnizate am obținut două procese suspecte și cinci evenimente de alarmă, iar scorul simplu a fost 7. Cele 12 teste au trecut. Citirea exportului real a arătat și limita analizei: procesele fără o cale disponibilă nu pot fi evaluate prin regula Temp sau Roaming.

Materiale consultate

1. Marius Dumitrașcu, Sesiunea 11. Obiecte și clase: prezentarea și suportul de curs furnizate.

2. Laboratorul 11. Obiecte și clase: fișa cu sarcinile A1-A4, B1-B4 și opționalele.

3. start_S11.zip: capturile procese.json și evenimente.json utilizate ca date de intrare.
