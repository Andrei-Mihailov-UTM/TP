# Lucrarea practică 8B

Andrei Mihailov, SI-262


## B1–B2. Pregătirea și metoda de depanare

În această lucrare am reparat programul inventar.py, care citește țintele din tinte.json, grupează porturile după serviciu și selectează gazdele cu porturi mai mari decât un prag. Rezultatul este salvat în raport_inventar.json.

Fișierele și remedierile sunt deja salvate în depozitul exercitiu-git, în folderul depanare. Starea inițială se găsește în commitul b9f8e04. Pentru refacerea raportului am verificat versiunile existente pe copii separate, fără să schimb istoricul.

![Figura 1. Rularea stării inițiale: lipsește „:” la definiția funcției.](capturi/00_b9f8e04.jpg)

La fiecare pas am citit ultima linie a erorii, am verificat linia indicată și am comparat modificarea cu versiunea următoare. După dispariția excepțiilor am verificat și rezultatul, deoarece programul putea termina fără eroare, dar cu date incomplete.

Capturile din raport au fost realizate la 8 decembrie 2026. Ele prezintă jurnalele rulărilor actuale, deschise în browser. Versiunile au fost extrase din Git prin citire, iar comenzile și ieșirile complete sunt păstrate în folderul rezultate.


## B3. Corectarea sintaxei și a indentării

În 9f6dadd a fost adăugat „:” după def incarca(cale). Următoarea rulare indică return None neindentat după except. Corecția din 403a00a permite pornirea programului, care ajunge apoi la un nume greșit.

![Figura 2. După corectarea sintaxei apare IndentationError.](capturi/01_9f6dadd.jpg)

![Figura 3. După corectarea indentării apare NameError pentru tinta.](capturi/02_403a00a.jpg)


## B4. Numele variabilei și conversia la text

Commitul bd87be3 schimbă tinta în tinte. Apoi len(tinte), care întoarce un număr, este convertit cu str() înainte de concatenare în 3af2eef. Rularea ajunge astfel la o țintă fără cheia serviciu.

![Figura 4. TypeError la concatenarea unui șir cu un număr.](capturi/03_bd87be3.jpg)

![Figura 5. Numărul țintelor este afișat; urmează KeyError pentru serviciu.](capturi/04_3af2eef.jpg)


## B4. Accesul la date și tipul pragului

În 0ad785f, accesul direct este înlocuit cu get și este adăugat return grupe. Acesta se află însă în buclă. Commitul 05c2c78 adaugă type=int pentru --prag; excepția dispare, dar rezultatul rămâne incomplet.

![Figura 6. Pragul primit ca text provoacă TypeError.](capturi/05_0ad785f.jpg)

![Figura 7. Conversia pragului funcționează, dar apare doar grupul ssh.](capturi/06_05c2c78.jpg)


## B5. Gruparea completă și serviciul absent

Commitul c790329 mută return grupe după buclă. În 75f395b, expresia t.get("serviciu", "necunoscut") stabilește numele grupului pentru cheia absentă. Se observă încă lipsa portului 80 și lista goală peste prag.

![Figura 8. Toate țintele sunt parcurse, dar serviciul absent apare ca None.](capturi/07_c790329.jpg)

![Figura 9. Serviciul absent este grupat sub numele necunoscut.](capturi/08_75f395b.jpg)


## B4–B5. Filtrarea și portul invalid

În da75ca2, return rezultat este mutat după bucla din peste_prag. Parcurgerea completă scoate la iveală portul „abc”. Remedierea ee3c21c folosește port_valid și continue pentru None, fără repetarea mesajului despre portul invalid.

![Figura 10. Conversia directă a portului abc provoacă ValueError.](capturi/09_da75ca2.jpg)

![Figura 11. Gazdele sunt filtrate corect; în grupul http încă lipsește portul 80.](capturi/10_ee3c21c.jpg)


## B5–B6. Păstrarea porturilor și rulările finale

Commitul f99852d creează lista unui serviciu numai dacă acesta nu există încă în grupe. Astfel, append păstrează și 80, și 8080. Rulările cu pragul 1000 și cu pragul implicit 1024 produc rezultatele cerute.

![Figura 12. Rezultatul corect pentru --prag 1000.](capturi/11_f99852d.jpg)

![Figura 13. Rezultatul corect pentru pragul implicit 1024.](capturi/12_prag_implicit.jpg)


## B6. Fișierul JSON și testele

Raportul JSON corespunde rezultatului așteptat: patru servicii și trei gazde peste prag. Cele șase teste verifică conversia porturilor, listele goale, datele invalide, serviciul absent, gruparea repetată și comparația strictă cu pragul.

![Figura 14. Conținutul raport_inventar.json și verificarea lui.](capturi/13_raport_json.jpg)

![Figura 15. Cele șase teste unittest au trecut.](capturi/14_teste.jpg)


## B6. Istoricul lucrării și concluzii

Istoricul existent conține pornirea, unsprezece commituri de remediere și salvarea raportului în c894f7e. Față de cei zece pași din fișă, accesul la serviciu și poziția lui return au necesitat corecții suplimentare. Refacerea raportului nu a creat commituri noi și nu a executat push.

![Figura 16. Istoricul existent al depanării, citit din depozitul local.](capturi/15_istoric.jpg)

Depozitul lucrării: https://github.com/Andrei-Mihailov-UTM/exercitiu-git. Fișierele programului sunt în depanare; în pachetul acestui raport, copia verificată se află în cod.

În urma lucrării, programul citește corect cele șase ținte, ignoră portul invalid și păstrează toate porturile unui serviciu. Am observat că o indentare greșită a lui return poate ascunde erori și poate produce rezultate incomplete. Verificarea ieșirii și a fișierului JSON a confirmat corectitudinea variantei finale.

Materiale consultate: fișa „Laboratorul 8, Lucrarea B. Unealta stricată, reparată cu git”, prezentarea și suportul sesiunii 8, fișierele inițiale și istoricul propriu. Verificările, capturile și refacerea raportului au fost realizate cu asistență Codex.
