TP 7 - Trusa de unelte HTTP
Andrei Mihailov, SI-262

Rulare din acest director, cu Python 3.9+:
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -X utf8 demonstratie.py
.venv\Scripts\python.exe -X utf8 main.py
.venv\Scripts\python.exe -X utf8 httptools.py
.venv\Scripts\python.exe -m unittest -v test_httptools
Linux: .venv/bin/python in loc de .venv\Scripts\python.exe.

httptools.py contine toate functiile din schelet, cu numele si parametrii ceruti.
Variabilele interne folosesc denumiri romanesti.
main.py contine bucla pentru PATHS; httptools.py poate fi rulat si direct.
demonstratie.py verifica partile 1-6 si autentificarea pe httpbin.org.
report.json pastreaza toate rezultatele ultimei rulari a main/httptools.
rezultate/ contine output real si copii distincte ale rapoartelor celor doua rulari.
test_httptools.py are 12 teste locale cu raspunsuri simulate; nu trimite cereri.

Verificat la 30.11.2026 cu Python 3.12.14 si requests 2.34.2.
Cererile reale merg exclusiv la httpbin.org. Valorile admin/secret sunt
credentialele publice de exemplu cerute de laborator, nu un cont personal.

report foloseste timeout=3; celelalte cereri au timeout=10.
seconds reprezinta response.elapsed: pana la primirea antetelor ultimului
raspuns, nu durata totala a lantului de redirectari si nici citirea intregului corp.
Un raspuns HTTP 404 este raportat ca 404; o eroare de transport are status None.
In main, reusita inseamna exact status 200, conform cerintei.
Functiile care citesc JSON intorc None si scriu eroarea pe stderr daca serverul
nu raspunde sau nu trimite datele asteptate. False in is_ok/check_login poate
insemna si o eroare de retea; mesajul stderr permite deosebirea.
Rezultatele observate: 3 pagini cu status 200, un 404 si un timeout; 12 teste OK.
Timpul si disponibilitatea serviciului public pot varia la alta rulare.

Material: Exercitiu_Trusa_de_unelte_HTTP (1).pdf, Emil Cebotaros, 13.10.2026.
