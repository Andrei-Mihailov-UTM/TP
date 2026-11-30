Lucrarea 9 — Colecții — Andrei Mihailov, SI-262

Părțile A și B sunt reunite în raportul Word. Fișa cere rezultate text,
fără capturi de ecran; jurnalele complete sunt în rezultate/.

Rulare din folderul Lucrarea_9 (sau Laborator9 în depozitul TP):
python demonstratie.py
python -m arsenal.privesc.enum arsenal/privesc/start
python -m arsenal.privesc.enum arsenal/privesc/start --json
python -m arsenal.privesc.diferenta arsenal/privesc/start
python -m arsenal.privesc.diferenta arsenal/privesc/start --json

Programul folosește numai biblioteca standard Python.
Raportul implicit este arsenal/privesc/enum.json, indiferent de directorul
din care se pornește programul. Această alegere respectă locația din lista
de livrabile a fișei. --iesire alta_cale.json permite o altă destinație.
--json scrie numai JSON pe stdout și nu salvează/modifică fișierul implicit.

Opționalul 1 — numai constatările cu risc mare:
python -m arsenal.privesc.enum arsenal/privesc/start --risc mare --json
Opționalul 3 — grupare cu setdefault: funcția grupeaza_dupa_risc(),
apelată în demonstratie.py. Lipsa câmpului risc la cron se grupează la normal,
conform modelului didactic; nu înseamnă că sarcinile au fost auditate ca sigure.
Opționalul pe o mașină Linux reală nu este executat: nu a fost furnizată o VM.

Testare (pytest este necesar doar pentru teste):
python -m pip install -r requirements-dev.txt
python -m pytest -q arsenal/privesc/test_diferenta.py
python -m pytest -q arsenal/privesc
Rezultate obținute: 1 passed pentru B4; 9 passed pentru toate testele.

Datele start/*.txt sunt copii identice cu cele din start_S09.zip.
Citirea elimină liniile goale și liniile care încep cu # după strip().
Parserul cron folosește formatul din probă: cinci câmpuri de timp, utilizator,
comandă. Nu este un parser complet pentru orice sintaxă crontab.
Lista GTFO și testul NOPASSWD sunt regulile de clasificare ale exercițiului,
nu o demonstrație că un anumit sistem poate fi compromis.

Rezultate:
14 rânduri SUID -> 13 căi distincte -> 4 cu risc mare.
sudo: 3 reguli, 2 cu risc mare. cron: 3 sarcini.
Utilizatori: ana, root, www-data.
Baza: 9 căi. Acum: 13 căi. Noi: 4, toate marcate cu risc mare în model.
Fișiere noi: /bin/cp, /usr/bin/find, /usr/bin/nmap, /usr/bin/vim.basic.
