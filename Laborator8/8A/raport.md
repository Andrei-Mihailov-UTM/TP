# Lucrarea practică 8A

Andrei Mihailov, SI-262


## Scopul și rezultatele lucrării

Lucrarea urmărește folosirea Git pentru salvarea modificărilor și sincronizarea lor cu GitHub. Am lucrat cu două depozite: exercitiu-git, creat întâi pe GitHub și clonat local, și exercitiu-2, inițializat pe calculator și publicat ulterior. Capturile personale păstrează pașii realizați la 20 octombrie 2026.

La încheierea părții A, exercitiu-git avea patru commituri și fișierele README.md, salut.py și .gitignore. Al doilea depozit conținea README.md. În prezent, primul depozit include și continuarea pentru lucrarea 8B; aceasta nu schimbă rezultatul exercițiilor A.

Depozitele lucrării

```text
https://github.com/Andrei-Mihailov-UTM/exercitiu-git
https://github.com/Andrei-Mihailov-UTM/exercitiu-2
```

Raportul reconstituie operațiile din capturile existente și le corelează cu istoricul Git. Nu a fost necesară recrearea depozitelor sau repetarea commiturilor.


## Configurarea și clonarea depozitului

Am verificat instalarea Git și am configurat numele autorului, adresa de e-mail, ramura implicită main și comportamentul git pull. Identitatea autorului este inclusă în fiecare commit; autentificarea la GitHub este un pas separat.

Am creat depozitul public exercitiu-git cu README, apoi am folosit git clone pentru a obține copia locală împreună cu istoricul și legătura origin. Comanda cd schimbă directorul curent, astfel încât următoarele comenzi să lucreze în depozitul corect.


## Primul program și primul push

Fișierul salut.py conține instrucțiunea print("Salut, GitHub!"). După rulare, git status l-a afișat ca fișier nou. git add salut.py a pregătit conținutul pentru commit, iar git commit a creat versiunea 92e04aa.

git push a trimis commitul către GitHub. Un commit salvează local o versiune; publicarea ei are loc numai după push. Captura de pe GitHub confirmă apariția fișierului salut.py.


## Sincronizarea și fișierele ignorate

Am modificat README.md direct pe GitHub, adăugând textul „Aici exersez git.”. În copia locală, git pull a adus commitul 1169f2b prin fast-forward. Citirea fișierului după pull confirmă că modificarea există și pe calculator.

Am creat mediul virtual .venv și fișierul .gitignore. Regulile .venv/ și __pycache__/ exclud mediul și fișierele generate de Python. Codul și descrierea proiectului rămân urmărite. Configurarea a fost salvată în commitul d77a423 și trimisă pe GitHub.

```text
.venv/
__pycache__/
```


## Istoricul și anularea unei modificări locale

git log --oneline a afișat cele patru commituri ale părții A. Pentru a observa o diferență, am adăugat temporar un al doilea print în salut.py. git diff a arătat rândul nou, iar git restore salut.py a refăcut versiunea salvată.

Mesajul „nothing to commit, working tree clean” confirmă că nu au rămas modificări locale. git restore poate elimina modificările nesalvate din fișierul indicat; de aceea îl folosesc numai după verificarea diferenței.

Ordinea de lucru este: modific fișierul, verific git diff și git status, pregătesc cu git add, salvez cu git commit și public cu git push. git pull aduce schimbările de pe depozitul la distanță.


## Depozitul pornit de pe calculator

Pentru exercitiu-2 am pornit de la un folder local. git init a creat structura Git, apoi am adăugat README.md cu textul „Al doilea depozit”. Commitul inițial are identificatorul 8940147.

Am legat proiectul de depozitul gol de pe GitHub cu git remote add origin. git push -u origin main a publicat ramura și a stabilit urmărirea origin/main. Verificarea din 30 noiembrie confirmă același commit pe ramura publicată.


## Concluzii și materiale consultate

Am parcurs cele două moduri de pornire a unui proiect Git: clonarea unui depozit existent și inițializarea unui folder local. Am verificat diferența dintre salvarea locală prin commit și publicarea prin push, precum și aducerea modificărilor prin pull.

Capturile sunt păstrate în folderul capturi, cu denumirile originale. Încadrarea lor în raport se bazează pe comenzile și rezultatele vizibile. Copia de cod include salut.py, README.md și .gitignore; README-ul celui de-al doilea depozit este păstrat separat.

Materiale consultate: fișa „Laboratorul 8, Lucrarea A. GitHub pas cu pas”; prezentarea și suportul sesiunii 8 „Tipuri de date și conversii explicite”; capturile personale și istoricul celor două depozite.

Pentru compararea structurii a fost consultat raportul colegului Inculeț Andrian pentru laboratorul 8. Rezultatele, capturile și identificatorii commiturilor din prezentul raport provin din depozitele proprii. Organizarea raportului și verificarea materialelor au fost asistate de Codex.
