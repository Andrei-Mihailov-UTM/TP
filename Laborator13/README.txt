Lucrarea practica 13 - with si pytest
Andrei Mihailov, SI-262

Lucrarea este realizata cu cele trei probe disponibile in start_S13.zip.
Fisierul raport.pdf mentionat in fisa nu este inclus in arhiva.

Rulare din Laborator13:
python -m pip install -r requirements-dev.txt
python -m arsenal.forensics.amprente arsenal/forensics/probe
python -m pytest -q arsenal/forensics/test_amprente.py
python -m pytest -q arsenal/forensics/test_suplimentar.py

Partea B se ruleaza separat:
Set-Location reparare
python -m pytest -q
Set-Location ..

Demonstratia completa:
python demonstratie.py
Demonstratia termina cu codul 1, deoarece cele doua suite principale au cate un
test esuat din cauza probei absente.

Sarcini:
A1: tip verifica toate semnaturile PNG/PDF/ZIP, apoi intoarce necunoscut.
A2: amprenta_fisier citeste cu with open(..., "rb") si calculeaza SHA-256.
Campul sha256 contine primele 16 caractere hexazecimale, conform fisei.
A3: scaneaza parcurge fisierele in ordine, fara subdirectoare; CLI cu argparse.
A4: trei teste, dintre care doua trec si unul cere proba PDF lipsa.
B1-B3: cele trei greseli au fost reparate succesiv, cu rulare dupa fiecare.
Optional: amprente_lenes foloseste yield; echivalenta si evaluarea la cerere
sunt verificate prin teste.

Etape B salvate in rezultate/B0_pytest.txt ... B3_pytest.txt:
0: 3 failed.
1: return necunoscut mutat dupa bucla -> 2 failed, 1 passed.
2: citire binara rb -> 2 failed, 1 passed.
3: prefix SHA-256 de 16 caractere -> 1 failed, 2 passed.
Ultimul esec: assert len(rez) == 4, dar sunt 3 fisiere.
reparatii.diff arata modificarile de cod.

La 8 decembrie 2026, Python 3.12.16:
A4: 2 passed, 1 failed.
B final: 2 passed, 1 failed.
Suplimentare: 9 passed (date sintetice numai in fisiere temporare de test).
Total pentru cele trei rulari separate: 13 passed, 2 failed.

Probele existente si test_amprente.py din reparare sunt identice cu arhiva.
Nu sunt incluse cache-uri sau medii virtuale. Nu sunt necesare capturi.
