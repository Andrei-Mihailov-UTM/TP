LUCRAREA PRACTICĂ 5 — ANDREI MIHAILOV, SI-262
Funcții, metode și importuri pe web

RULARE (Python 3.9 sau mai nou)
Deschideți un terminal în directorul web_lab și executați:
  python -m venv .venv
  .venv\Scripts\python.exe -m pip install -r requirements.txt
  .venv\Scripts\python.exe -X utf8 part1_imports.py
  .venv\Scripts\python.exe -X utf8 part2_methods.py
  .venv\Scripts\python.exe -X utf8 part3_functions.py
  .venv\Scripts\python.exe -X utf8 part4_modules.py
  .venv\Scripts\python.exe -X utf8 webtools.py
  .venv\Scripts\python.exe -X utf8 main.py https://cybercor.org
  .venv\Scripts\python.exe -X utf8 bonus_bs4.py
  .venv\Scripts\python.exe -X utf8 -m unittest -v test_webtools
Pe Linux, înlocuiți .venv\Scripts\python.exe cu .venv/bin/python.
Rulați scripturile pe rând, nu simultan. Există pauze de o secundă între cereri.
main.py acceptă numai adresa permisă în laborator. Nu accesează linkurile extrase.

STRUCTURĂ
part1_imports.py: exercițiile 1–8.
part2_methods.py: exercițiile 9–20.
part3_functions.py: apelurile exercițiilor 21–34; definițiile sunt în webtools.py,
  ca urmare a mutării funcțiilor cerute în partea 5.
part4_modules.py: exercițiile 35–43; funcțiile reutilizabile sunt în webtools.py.
webtools.py și main.py: exercițiile 44–50, inclusiv export CSV și JSON.
bonus_bs4.py: comparație cu BeautifulSoup.
test_webtools.py: 9 teste locale independente de rețea.
headers.json, report.csv, report.json: rezultate reale ale execuției.
rezultate/: jurnale UTF-8, inventarul execuțiilor și sursa HTML verificată.
capturi/: capturi autentice ale jurnalelor deschise în Chrome și ale sursei web.

OBSERVAȚII DIN EXECUȚIA DIN 30.11.2026
Python 3.12.14; requests 2.34.2; BeautifulSoup 4.15.0.
Pagina principală: HTTP 200, titlu CYBERCOR. HTTP se redirecționează cu 301 la HTTPS.
urllib.urlopen primește HTTP 403, corp «error code: 1010»; eroarea este tratată
și prezentată ca atare. Nu s-a înlocuit cu un rezultat reușit.
Calea /this-page-does-not-exist răspunde 200: raise_for_status nu ridică HTTPError.
Ramura de eroare HTTP a fost verificată separat în teste locale controlate.
HTML-ul inițial are 1 href (resursă CSS) și 0 taguri img. Parserul a trecut
testul cu 3 imagini cunoscute. JavaScript nu este executat de requests.
Scorul 3/5 măsoară prezența antetelor, nu securitatea generală a site-ului.
robots.txt conține 31 directive Disallow: / în grupuri de agenți. Lista păstrează
toate aparițiile; nu înseamnă 31 de căi distincte sau o interdicție universală.
Valorile DNS, certificatele, timpii și conținutul se pot schimba la alte rulări.

REGULA ANTETELOR
Enunțul general rezervă antetele personalizate pentru httpbin.org, iar ex. 47
cere DEFAULT_HEADERS în fetch. Constanta este definită, importată și utilizată
în fetch doar pentru httpbin.org. Ex. 20 confirmă efectiv User-Agent-ul la server.

CAPTURI ȘI TESTE
Capturile reprezintă fișierele jurnal efective deschise în browser, fără o
consolă simulată și fără schimbarea valorilor. Jurnalele integrale sunt alături.
Testele locale cu mock verifică ramuri de eroare și nu sunt rezultate ale site-ului.

MATERIALE CONSULTATE
Laborator_Python_web (3).docx — enunțul celor 50 de exerciții.
Prezentarea și suportul de curs TP, Sesiunea 5 — Marius Dumitrașcu.
Exemplu de structură analizat: https://github.com/inculet-andrian/tehnici-de-programare/tree/main/Laborator5
Implementarea de aici este proprie; rezultatele și capturile au fost obținute local.

Predare: web_lab_Andrei_Mihailov.zip. Raportul Word se livrează separat.
