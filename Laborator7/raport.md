# Lucrarea practică 7

Andrei Mihailov, SI-262


## Scopul și organizarea lucrării

În această lucrare am construit o trusă de funcții HTTP în Python, folosind biblioteca requests și serviciul de test httpbin.org. Am trimis parametri și anteturi, am comparat JSON cu formularele, am urmărit redirecționări și am verificat păstrarea cookie-urilor. Programul final a analizat cinci adrese și a afișat paginile cu status 200, în ordinea descrescătoare a timpului.

Am păstrat numele funcțiilor și parametrii din scheletul exercițiului. Variabilele interne au nume precum raspuns, anteturi, sesiune și rezultate. Constanta BASE este folosită la construirea tuturor adreselor.

| Parte | Funcții realizate |
| --- | --- |
| 1. Parametri | search, search_url |
| 2. Anteturi | fetch_with_agent, default_agent |
| 3. Date POST | post_json, post_form |
| 4. Stări HTTP | describe_status, is_ok |
| 5. Redirecționări | count_redirects, final_url, first_hop |
| 6. Cookie-uri | cookie_demo, no_session_demo |
| 7. Raport | report și main |
| 8. Bonus | check_login și modulul main.py |

Am executat codul la 30 noiembrie 2026, cu Python 3.12.14 și requests 2.34.2. Folderul Andrei_Mihailov conține codul, dependențele și rezultatele. Jurnalele reale sunt salvate ca text, iar rapoartele complete sunt în format JSON.

Rezultatul programului final a fost de trei pagini reușite și două eșuate. Separat, cele 12 teste locale au trecut. Cererile reale și testele cu răspunsuri simulate sunt păstrate în jurnale distincte.


## Parametri și anteturi

search transmite dicționarul prin params= și citește cheia args din răspuns. În search_url am folosit adresa din response.url. requests se ocupă de codarea caracterelor speciale, astfel încât semnul & din valoare să nu fie confundat cu separatorul dintre parametri.

```text
def search(params):
    return _camp_json(
        _cerere('get', '/get', params=params), 'args')

def search_url(params):
    raspuns = _cerere('get', '/get', params=params)
    return raspuns.url if raspuns is not None else None
```

```text
search({'q': 'python', 'page': '2'})
-> {'page': '2', 'q': 'python'}
search({'q': 'hello world & co'})
-> {'q': 'hello world & co'}
search_url({'q': 'hello world & co'})
-> https://httpbin.org/get?q=hello+world+%26+co
```

Pentru fetch_with_agent am transmis un dicționar headers cu User-Agent. default_agent trimite cererea fără modificarea anteturilor. Am citit valoarea raportată de server, pentru a verifica ce a ajuns efectiv la destinație.

| Apel | Valoare întoarsă |
| --- | --- |
| fetch_with_agent("MyBot/1.0") | MyBot/1.0 |
| default_agent() | python-requests/2.34.2 |

Funcția auxiliară _cerere construiește URL-ul din BASE și cale și tratează erorile de transport. _camp_json verifică statusul, decodează JSON și citește câmpul cerut. Dacă serverul nu răspunde sau trimite un format neașteptat, funcția afișează eroarea și întoarce None.


## Date POST și coduri de stare

post_json trimite datele prin json=, iar post_form prin data=. În primul caz, numărul și lista își păstrează tipurile în JSON. În formular, câmpurile sunt transmise ca valori text. Diacriticele din Bălți s-au păstrat în răspuns.

```text
post_json({'name': 'Ana', 'age': 19, 'tags': ['a', 'b']})
-> {'age': 19, 'name': 'Ana', 'tags': ['a', 'b']}

post_form({'user': 'ana', 'city': 'Bălți'})
-> {'city': 'Bălți', 'user': 'ana'}
```

describe_status clasifică status_code primit, nu valoarea argumentului. Acest lucru contează dacă serviciul răspunde cu o eroare diferită de cea cerută. Pentru 2xx întoarce succes, pentru 4xx eroare client, iar pentru 5xx eroare server.

| Apel | Rezultat |
| --- | --- |
| describe_status(200) | succes |
| describe_status(404) | eroare client |
| describe_status(503) | eroare server |
| is_ok(204) | True |
| is_ok(500) | False |

is_ok folosește raise_for_status() într-un bloc try/except. Un 404 sau 500 nu oprește programul. În schimb, report păstrează codul HTTP în fișă chiar și pentru un răspuns 404, pentru a putea distinge răspunsul serverului de o eroare de conexiune.

```text
try:
    raspuns.raise_for_status()
    return True
except requests.HTTPError:
    return False
```

Am folosit verificarea raspuns is not None. Un obiect Response cu status 404 poate fi evaluat ca fals într-o condiție; el rămâne totuși un răspuns real și nu trebuie confundat cu lipsa conexiunii.


## Redirecționări și cookie-uri

count_redirects citește lungimea listei history. final_url citește adresa răspunsului final. Pentru first_hop am dezactivat urmărirea redirecționărilor cu allow_redirects=False și am citit antetul Location al primului răspuns.

| Apel | Rezultat real |
| --- | --- |
| count_redirects(3) | 3 |
| final_url(2) | https://httpbin.org/get |
| first_hop(3) | /relative-redirect/2 |

```text
raspuns = _cerere('get', f'/redirect/{n}',
                  allow_redirects=False)
return raspuns.headers.get('Location')
```

În cookie_demo am creat o singură Session. Prima cerere setează cookie-ul, iar următoarea cerere citește ce vede serverul. Sesiunea păstrează cookie-ul între aceste apeluri. Blocul with închide sesiunea la final.

```text
with requests.Session() as sesiune:
    raspuns = sesiune.get(BASE + '/cookies/set',
                          params={name: value}, timeout=10)
    raspuns.raise_for_status()
    return _camp_json(
        sesiune.get(BASE + '/cookies', timeout=10), 'cookies')
```

În no_session_demo am folosit două apeluri requests.get independente și nu am transmis manual cookie-urile. A doua cerere a întors un dicționar gol, așa cum cere exercițiul.

```text
cookie_demo('theme', 'dark') -> {'theme': 'dark'}
no_session_demo('theme', 'dark') -> {}
```


## Raportul final

report cere adresa BASE + path cu timeout de 3 secunde. Întoarce statusul, URL-ul final, numărul redirecționărilor, timpul și Content-Type. La timeout sau eroare de rețea întoarce status None și o explicație scurtă, astfel încât bucla să continue.

```text
raspuns = requests.get(BASE + path, timeout=3)
return {
    'status': raspuns.status_code,
    'final_url': raspuns.url,
    'redirects': len(raspuns.history),
    'seconds': raspuns.elapsed.total_seconds(),
    'content_type': raspuns.headers.get('Content-Type', '')
}
```

| Cale | Status | Redirecționări | Secunde / eroare |
| --- | --- | --- | --- |
| /get | 200 | 0 | 0.587272 |
| /redirect/2 | 200 | 2 | 0.128881 |
| /delay/1 | 200 | 0 | 1.483716 |
| /status/404 | 404 | 0 | 0.496651 |
| /delay/5 | None | — | timeout: 3 secunde |

seconds provine din response.elapsed și măsoară până la primirea anteturilor ultimului răspuns. Nu este durata totală a lanțului de redirecționări și nici timpul pentru citirea completă a corpului. Din acest motiv, valoarea pentru /redirect/2 poate fi mai mică decât cea pentru /get.

În main am păstrat toate fișele într-o listă, apoi am selectat numai status 200 și am sortat descrescător după seconds. Numărul eșecurilor este diferența dintre toate paginile și cele cu status 200. Fișierul JSON păstrează și paginile care nu sunt afișate.

```text
/delay/1 -> 200, 1.484 secunde
/get -> 200, 0.587 secunde
/redirect/2 -> 200, 0.129 secunde
Reusite: 3 | Esuate: 2
```


## Bonusul și verificarea codului

check_login transmite auth=(user, password) către /basic-auth/admin/secret. Valorile admin și secret sunt datele publice de test din exercițiu. Nu sunt datele unui cont personal. Statusul 200 înseamnă că serverul le-a acceptat, iar 401 duce la False.

```text
check_login('admin', 'secret') -> True
check_login('admin', 'gresit') -> False
```

Am mutat bucla principală în main.py. httptools.py păstrează funcțiile și un punct de intrare care apelează main din modulul nou. Am verificat ambele comenzi: python main.py și python httptools.py. Ambele au afișat trei reușite și două eșecuri.

Cele 12 teste locale folosesc mock pentru cazuri controlate. Ele nu înlocuiesc cererile reale, ci verifică erori și condiții care trebuie să rămână corecte indiferent de disponibilitatea serviciului public.

| Grup | Verificare |
| --- | --- |
| Parametri și POST | params, headers, json și data sunt transmise corect |
| Stări HTTP | Clasificarea răspunsului real; 404 și 503 nu opresc programul |
| Redirecționări | history, URL final și oprirea la primul răspuns |
| Cookie-uri | O singură Session; două GET independente fără cookie transferat |
| Erori | Timeout, lipsa conexiunii și răspuns JSON invalid |
| Raport | Timeout=3, câmpuri și durată numerică |
| Main și bonus | Sortare, filtrare, numărare și auth |

```text
python -m unittest -v test_httptools
Ran 12 tests in 0.015s
OK
```

Toate apelurile de demonstrație au răspuns în această execuție. /delay/5 a depășit timeout-ul de trei secunde în raport, comportament așteptat. Jurnalele complete se află în rezultate/.


## Rulare și concluzii

Se deschide terminalul în folderul Andrei_Mihailov și se execută comenzile de mai jos. În Linux se folosește .venv/bin/python în locul căii Windows. Cererile reale necesită internet, dar testele locale nu trimit cereri.

```text
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -X utf8 demonstratie.py
.venv\Scripts\python.exe -X utf8 main.py
.venv\Scripts\python.exe -X utf8 httptools.py
.venv\Scripts\python.exe -m unittest -v test_httptools
```

report.json este raportul ultimei rulări. Fișierele rezultate/main_report.json și rezultate/modul_report.json păstrează separat rezultatele obținute prin cele două puncte de intrare. README.txt explică structura proiectului și comportamentul funcțiilor la eroare.

În urma lucrării am înțeles cum params, headers, json și data schimbă părți diferite ale cererii HTTP. Am verificat practic diferența dintre o sesiune care păstrează cookie-uri și apelurile independente. Redirecționările au arătat de ce URL-ul cerut poate fi diferit de cel final.

Tratarea erorilor permite continuarea programului și păstrarea unui raport complet. Un răspuns 404 înseamnă că serverul a răspuns, iar timeout-ul indică faptul că nu am obținut răspunsul în limita configurată. Valorile de timp pot diferi la o nouă execuție, de aceea am păstrat rezultatele reale și momentul rulării.

Material consultat

Emil Cebotaros, Exercițiu de pregătire: Trusa de unelte HTTP, 13 octombrie 2026. Documentul Exercitiu_Trusa_de_unelte_HTTP (1).pdf furnizat pentru lucrarea 7.
