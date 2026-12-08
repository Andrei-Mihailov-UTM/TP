Lucrarea practica 11 - Obiecte si clase
Andrei Mihailov, SI-262

Rulare din Laborator11, directorul care contine arsenal:
python -m pip install -r requirements-dev.txt
python -m arsenal.windows.inventar arsenal/windows/start
python -m arsenal.windows.inventar arsenal/windows/start --json
python -m pytest -q arsenal/windows/test_inventar.py
python -m pytest -q arsenal/windows
python demonstratie.py

Programul foloseste biblioteca standard Python; pytest este necesar doar la teste.
Demonstratia salveaza iesirile reale si codurile de terminare in rezultate.
Fisierele de start sunt identice cu cele din start_S11.zip.

Sarcini obligatorii:
A1-A2: Proces, campuri si metoda e_suspect.
A3: Eveniment, campuri si metoda e_suspect.
A4: procese_din_json si evenimente_din_json.
B1: Inventar.din_json si __len__.
B2: suspecte si pe_user (dict utilizator -> lista numelor).
B3: argparse, rezumat text si JSON cu asdict.
B4: doua teste in test_inventar.py, inclusiv comparatii prin __eq__.
Alte zece teste sunt in test_suplimentar.py.

Rezultat pentru capturile furnizate:
7 procese, 2 suspecte (update.exe si svch0st.exe).
8 evenimente, 5 alarme (4625 de trei ori, 7045 si 1102).
JSON: procese_suspecte si evenimente_alarma contin doar alarmele.

Optionale realizate:
Eveniment.explica() descrie ID-urile 4625, 1102 si 7045, nivelul critic
si cazul fara regula speciala.
Inventar.scor(evenimente) aduna numarul proceselor suspecte si al alarmelor.
Lista evenimentelor este transmisa ca argument, deoarece Inventar pastreaza
lista proceselor conform scheletului. Pentru capturi, scorul este 7.
Scorul este o numaratoare simpla, nu o probabilitate sau un diagnostic.

Export real in PowerShell (optional, poate necesita drepturi suplimentare):
.\export_procese.ps1
python analiza_locala.py local/procese.json
python demonstratie.py --local local/procese.json

export_procese.ps1 foloseste Get-Process -IncludeUserName, selecteaza campurile
pid, nume, user si cale, apoi foloseste ConvertTo-Json. Inventarul standard
nu accepta direct toate proprietatile unui obiect Get-Process brut.
Exportul personal ramane in local/, exclus prin .gitignore.
analiza_locala.py afiseaza numai numere, fara nume de conturi sau cai.
Datele de test ale profesorului nu sunt inlocuite cu datele calculatorului.

La executia din 8 decembrie 2026: 319 procese reale exportate,
169 fara cale disponibila si 169 fara utilizator disponibil,
0 procese selectate dupa caile accesibile. Lipsa unei cai nu confirma
siguranta procesului. Aceste numere se pot schimba la o noua executie.
Exportul brut nu este inclus in pachet; rezultatele agregate sunt in
rezultate/inventar_real.json si rezultate/inventar_real.txt.
Rularea demonstratiei fara --local nu repeta inventarul real.

Implementarea normalizeaza literele si separatorii pentru regula Temp/Roaming.
Nivelul critical este comparat fara distinctie intre litere mari si mici.
Citirea utf-8-sig accepta si BOM-ul exportat de Windows PowerShell.
Fisierele lipsa, JSON-ul invalid si campurile lipsa sunt raportate la citire
cu codul 2. Tipurile declarate in dataclass nu sunt validare automata:
intrarea trebuie sa respecte schema din fisierele de start.

Raportul Word si raport.md descriu implementarea si rezultatele efective.
Nu sunt necesare capturi de ecran conform fisei.
