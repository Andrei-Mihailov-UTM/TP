LUCRAREA PRACTICĂ 8 — Andrei Mihailov, SI-262

8A/ — partea A, preluată fără modificări din pachetul anterior.
8B/ — raportul B refăcut integral, în DOCX și PDF.
8B/capturi/ — 16 capturi noi, realizate la 08.12.2026.
8B/cod/ — programul final, datele, raportul JSON și testele.
8B/rezultate/ — jurnalele rulărilor și diferențele din commiturile existente.

Capturile B sunt capturi autentice ale browserului care afișează jurnalele
rulărilor actuale pe copii ale versiunilor din Git. Nu sunt capturi istorice
ale executării commiturilor. Nu au fost create commituri noi și nu s-a făcut push.

Depozit exercițiu: https://github.com/Andrei-Mihailov-UTM/exercitiu-git
Depozit pentru raport: https://github.com/Andrei-Mihailov-UTM/TP
Destinație propusă în TP: Laborator8/ (conținutul acestui director).

Verificare, din 8B/cod:
python inventar.py tinte.json --prag 1000
python inventar.py tinte.json
python -m unittest -v test_inventar

Rezultate: ambele rulări corecte, JSON verificat, 6 teste trecute.
Fișa opțională de extindere a recon.py nu este inclusă în partea B1–B6.
