Lucrarea practica 10 - Functii si exceptii
Andrei Mihailov, SI-262

Rulare din Laborator10 (directorul care contine arsenal):
python -m pip install -r requirements-dev.txt
python -m arsenal.aparare.parse_auth arsenal/aparare/start/auth.log
python -m arsenal.aparare.detector arsenal/aparare/start/auth.log
python -m arsenal.aparare.detector arsenal/aparare/start/auth.log --prag 2
python -m arsenal.aparare.detector arsenal/aparare/start/auth.log --json
python -m arsenal.aparare.detector arsenal/aparare/start/auth.log --top 1
python -m pytest -q arsenal/aparare/test_detector.py
python -m pytest -q arsenal/aparare
python demonstratie.py

Codul foloseste biblioteca standard Python. pytest este necesar pentru teste.
Demonstratia rescrie numai propriile rezultate din folderul rezultate.
Datele de start sunt identice cu auth.log din start_S10.zip.

Sarcini:
A1-A4: arsenal/aparare/parse_auth.py
B1-B3: arsenal/aparare/detector.py
B4: arsenal/aparare/test_detector.py (2 teste)
Teste suplimentare: arsenal/aparare/test_parse_auth.py (8 teste)
Raport: TP. Lucrare practica 10.docx (numele real include diacritice)
Varianta text a raportului: raport.md
Rezultate reale: rezultate/*.txt, raport.json si executii.json

Rezultat: 15 esecuri, 203.0.113.9: 13, 198.51.100.7: 2.
Cu pragul 10 este selectata prima adresa; cu pragul 2 sunt selectate ambele.
esecuri din JSON este lista fiselor, pe_ip este numaratoarea,
suspecti este lista perechilor [ip, numar].

--top N limiteaza doar numaratoarea afisata (inclusiv pe_ip din JSON).
Determinarea suspectilor si lista esecurilor folosesc toate datele.
--prag si --top accepta intregi pozitivi. Argumentele invalide dau codul 2.
Apelul direct suspecti({}, 0) ridica ValueError (B2, codul 1 asteptat).
Un fisier lipsa afiseaza "nu gasesc" pe stderr si intoarce lista goala,
conform scheletului. Programul continua cu zero esecuri si codul 0.
Acest caz nu trebuie interpretat ca un jurnal analizat fara incidente.

Implementate toate sarcinile obligatorii A1-A4 si B1-B4, plus --top.
Optionalele --fereastra si jurnalul unei masini Linux reale nu sunt incluse.
Analiza se bazeaza pe intregul jurnal furnizat si pe tiparul din fisa.
Raportarea BRUTE FORCE indica depasirea pragului, nu o autentificare reusita.

Validare la 8 decembrie 2026, Python 3.12.16: 10 teste trecute,
12 comenzi cu codurile asteptate. Fara capturi, conform fisei.
