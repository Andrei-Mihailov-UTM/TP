# Lucrare practică Nr. 13

Andrei Mihailov, SI-262

## SCOPUL ȘI ORGANIZAREA LUCRĂRII

În această lucrare am realizat o unealtă de forensics care identifică tipul fișierelor după primii octeți și calculează un prefix al amprentei SHA-256. Partea A folosește with pentru citirea binară și teste pytest pentru verificare. În partea B am rulat și reparat succesiv unealta furnizată, păstrând testele profesorului neschimbate.

Am folosit materialele sesiunii 13 și fișierele din start_S13.zip. Probele sunt organizate în arsenal/forensics/probe, iar exercițiul de reparare este păstrat separat, împreună cu testele lui.

```text
Probe analizate:
arhiva.zip
imagine.png
note.txt
```

Codul implementează tip, amprenta_fisier, scaneaza și interfața din terminal. Am realizat și opționalul amprente_lenes, care produce fișele cu yield. Funcțiile sunt simple și folosesc biblioteca standard; pytest este necesar numai pentru teste.

Am executat programele la 8 decembrie 2026, cu Python 3.12.16. Am verificat rezultatele pe probele primite și am salvat ieșirile testelor după fiecare reparație. Raportul prezintă implementarea, rezultatele scanării și observațiile făcute în timpul testării.

## PARTEA A  TIPUL ȘI CITIREA CU WITH

La A1, tip parcurge semnăturile PNG, PDF și ZIP. startswith compară octeții de la începutul datelor. Dacă nu există nicio potrivire, funcția întoarce necunoscut după încheierea buclei.

```text
def tip(head):
    for semnatura, nume in MAGIC.items():
        if head.startswith(semnatura):
            return nume
    return "necunoscut"
```

Poziția ultimului return este importantă. Dacă ar fi în interiorul buclei, o nepotrivire cu prima semnătură ar opri verificarea și un PDF nu ar mai fi recunoscut. Proba de la A1 a întors rezultatul cerut.

```text
PNG PDF necunoscut
```

La A2, amprenta_fisier deschide fișierul în modul rb și citește octeți. Blocul with închide fișierul la ieșire. Calculul hash-ului și construirea dicționarului sunt făcute după închiderea resursei.

```text
def amprenta_fisier(cale):
    with open(cale, "rb") as fisier:
        date = fisier.read()
    return {"nume": os.path.basename(cale),
            "tip": tip(date[:8]),
            "sha256": hashlib.sha256(date).hexdigest()[:16]}
```

Fișa conține numele de bază, tipul și primele 16 caractere hexazecimale ale SHA-256. Acesta este un prefix de 64 de biți, nu amprenta completă de 256 de biți. Îl folosesc deoarece așa cere laboratorul; nu reprezintă o garanție absolută de unicitate.

with nu prinde excepția: el închide resursa, iar eroarea se propagă. Pentru un fișier lipsă, funcția ridică FileNotFoundError. În interfața din terminal, erorile de acces sunt afișate clar și produc codul de terminare 2.

## PARTEA A  SCANAREA ȘI REZULTATELE

La A3, scaneaza parcurge numele în ordine alfabetică și prelucrează numai căile care sunt fișiere. Subdirectoarele sunt ignorate. Pentru fiecare fișier este adăugată în listă fișa întoarsă de amprenta_fisier.

```text
def scaneaza(folder):
    rezultat = []
    for nume in sorted(os.listdir(folder)):
        cale = os.path.join(folder, nume)
        if os.path.isfile(cale):
            rezultat.append(amprenta_fisier(cale))
    return rezultat
```

main citește argumentul folder cu argparse și afișează câte un rând pentru fiecare fișă. Importul modulului nu execută scanarea; apelul main este protejat prin verificarea __name__.

```text
python -m arsenal.forensics.amprente arsenal/forensics/probe

arhiva.zip     ZIP         e026715077436f53
imagine.png    PNG         ea3a9848da7e6c1d
note.txt       necunoscut  27f8884260c60ec9
```

Cele trei prefixe coincid cu valorile indicate în fișă pentru fișierele analizate. Rezultatele complete sunt păstrate în jurnalul A2_A3_scanare.txt.

Semnătura identifică numai începutul fișierului. Funcția nu validează structura completă a unui PNG, PDF sau ZIP și nu folosește extensia ca dovadă a tipului. note.txt este necunoscut deoarece textul său nu începe cu una dintre cele trei semnături.

Probele furnizate sunt foarte mici: arhiva.zip are 29 de octeți, imagine.png are 44, iar note.txt are 33. Le-am păstrat exact cum au fost primite. Analiza citește datele și nu încearcă să execute sau să repare conținutul lor.

## PARTEA A  TESTELE ȘI CĂILE DE EROARE

La A4 am scris cele trei teste cerute. Primul verifică toate semnăturile cunoscute și cazul necunoscut. Al doilea verifică fișa PNG, inclusiv prefixul fix ea3a9848da7e6c1d. Al treilea cere cele patru probe prevăzute de laborator.

```text
def test_scaneaza_toate():
    rezultat = scaneaza(PROBE)
    assert len(rezultat) == 4
    assert [f["nume"] for f in rezultat] == [
        "arhiva.zip", "imagine.png", "note.txt", "raport.pdf"]
```

```text
python -m pytest -q arsenal/forensics/test_amprente.py

2 passed, 1 failed
E  AssertionError: assert 3 == 4
```

Testele pentru detecție și hash trec. Verificarea numărului de fișiere așteaptă patru probe, dar în arhiva primită sunt trei; de aici rezultatul 3 == 4.

Cele nouă teste suplimentare folosesc cazuri controlate: fișier gol, hash-ul cunoscut pentru abc, schimbarea unui octet, extensie greșită, ordine alfabetică, ignorarea subdirectoarelor, căi inexistente, închiderea fișierului, generator și interfața din terminal.

```text
with pytest.raises(FileNotFoundError):
    amprente.amprenta_fisier(tmp_path / "lipsa.txt")

python -m pytest -q arsenal/forensics/test_suplimentar.py
9 passed
```

Un test scrie temporar un fragment cu semnătura %PDF într-un fișier cu extensia .txt. Astfel verifică dacă tipul este stabilit după conținut, fără să modifice probele primite.

Verificarea cu with urmărește închiderea fișierului folosit de unealtă. Separat, o eroare ZeroDivisionError ridicată într-un bloc with confirmă că fișierul este închis chiar când excepția se propagă.

## PARTEA B  REPARAREA SUCCESIVĂ

La B1 am rulat suita originală din directorul reparare, înainte de schimbarea codului. Cele trei teste au eșuat. În funcția tip, return necunoscut era în buclă; citirea era în mod text; prefixul amprentei avea numai opt caractere.

```text
Etapa 0: 3 failed
Etapa 1: 2 failed, 1 passed
Etapa 2: 2 failed, 1 passed
Etapa 3: 1 failed, 2 passed
```

Prima reparație mută return necunoscut după buclă. Testul pentru PDF începe să treacă. A doua reparație schimbă open(cale) în open(cale, "rb"), astfel încât datele să fie bytes pentru startswith și hashlib.

```text
with open(cale, "rb") as f:
    date = f.read()
```

După corectarea modului de citire, numărul testelor trecute nu crește imediat. Testul PNG ajunge la comparația hash-ului și observă prefixul prea scurt, iar scanarea ajunge la verificarea numărului de fișiere. Acest rezultat diferă de indicația simplificată că fiecare reparație trebuie să adauge un test trecut.

A treia reparație înlocuiește [:8] cu [:16] la amprentă. Testul PNG trece. Ultimul test continuă să eșueze fiindcă trei fișiere nu pot satisface cerința de patru probe.

```text
"sha256": hashlib.sha256(date).hexdigest()[:16]

python -m pytest -q
1 failed, 2 passed
E  AssertionError: assert 3 == 4
```

Testele profesorului și probele primite au rămas identice la nivel de octeți cu cele din start_S13.zip. Jurnalele B0_pytest.txt până la B3_pytest.txt păstrează fiecare etapă. Fișierul reparatii.diff arată cele trei modificări de cod.

## GENERATORUL ȘI VERIFICĂRILE SUPLIMENTARE

Opționalul amprente_lenes produce câte o fișă prin yield. Apelul creează un generator, iar citirea fișierelor se face când sunt cerute elementele. Pentru aceleași probe, transformarea generatorului în listă produce același rezultat ca scaneaza.

```text
def amprente_lenes(folder):
    for nume in sorted(os.listdir(folder)):
        cale = os.path.join(folder, nume)
        if os.path.isfile(cale):
            yield amprenta_fisier(cale)
```

```text
list(amprente_lenes(PROBE)) == scaneaza(PROBE)
True
```

Testul pentru evaluarea la cerere creează generatorul, modifică un fișier și abia apoi cere primul element cu next. Fișa conține hash-ul conținutului nou. Astfel, testul verifică faptul că rezultatul nu a fost calculat anticipat.

Generatorul nu păstrează toate fișele deodată, dar os.listdir și sorted construiesc lista numelor. În plus, amprenta_fisier citește fiecare fișier integral. Soluția urmează scheletul cursului și nu pretinde că utilizează memorie constantă pentru fișiere oricât de mari.

demonstratie.py rulează separat comenzile părții A, testele suplimentare și suita din reparare. Pentru fiecare execuție salvează stdout, stderr și codul de terminare. În această rulare se încheie cu codul 1, corespunzător testelor eșuate.

```text
Partea A: 2 passed, 1 failed
Teste suplimentare: 9 passed
Partea B: 2 passed, 1 failed
```

Codul 2 pentru un folder inexistent este verificat separat ca rezultat așteptat. Nu este confundat cu un eșec al testelor pe probe. Fișierele executii.json și jurnalele text păstrează această distincție.

## RULARE ȘI CONCLUZII

Comenzile se execută din Laborator13. Partea B rămâne un exercițiu separat, deoarece testele profesorului importă modulul amprente din directorul reparare. Am păstrat această organizare.

```text
python -m pip install -r requirements-dev.txt
python -m arsenal.forensics.amprente arsenal/forensics/probe
python -m pytest -q arsenal/forensics/test_amprente.py
python -m pytest -q arsenal/forensics/test_suplimentar.py
cd reparare
python -m pytest -q
cd ..
python demonstratie.py
```

În această lucrare am folosit with pentru citirea fișierelor și pytest pentru verificarea rezultatelor. Am identificat tipul celor trei probe și am calculat amprentele lor. Repararea pas cu pas m-a ajutat să observ cum o greșeală poate ascunde următoarea eroare.

Am verificat și generatorul cu yield, care produce aceleași fișe la cerere. În total au trecut 13 teste. Cele două verificări ale numărului de probe au rămas eșuate deoarece raport.pdf nu este inclus în arhiva primită.

Materiale consultate

1. Marius Dumitrașcu, Sesiunea 13. with și pytest: prezentarea și suportul de curs furnizate.

2. Laboratorul 13. with și pytest: fișa cu sarcinile A1-A4, B1-B3 și generatorul opțional.

3. start_S13.zip: probele disponibile, unealta de reparat și testele profesorului.
