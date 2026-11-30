TP 6 - Informatii invizibile, forensics si steganografie
Andrei Mihailov, SI-262

Rulare din directorul Laborator6 (Python 3.9+):
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe probe/pregateste.py
.venv\Scripts\python.exe arsenal/forensics/decode.py probe/mesaj.txt --fisier
.venv\Scripts\python.exe arsenal/forensics/decode.py probe/xor.bin --fisier --xor --iesire rezultate/xor.json
.venv\Scripts\python.exe arsenal/forensics/decode.py probe/hashuri.txt --fisier --dictionar probe/wordlist.txt --iesire rezultate/hashuri.json
.venv\Scripts\python.exe arsenal/forensics/forensics.py
.venv\Scripts\python.exe arsenal/forensics/stego.py ascunde probe/foto.jpg "FLAG{ascuns_in_pixeli}" stego.png
.venv\Scripts\python.exe arsenal/forensics/stego.py dezvaluie stego.png
.venv\Scripts\python.exe -X utf8 demonstratie.py
.venv\Scripts\python.exe -m unittest discover -s teste -v

In Linux: .venv/bin/python in loc de .venv\Scripts\python.exe.
Cod verificat cu Python 3.12.14 si Pillow 13.0.0. Nu necesita retea la executie.
Generatorul probe/pregateste.py este cel furnizat de profesor, copiat nemodificat.
Rularea lui rescrie probele in acelasi director. Nu foloseste fisiere personale.

Structura:
arsenal/forensics/decode.py - A2-A7, inclusiv CLI si scrierea fisa.json.
demonstratie.py - A1, rezultate sintetizate si challenge-ul optional cu MD5.
arsenal/forensics/forensics.py - B1-B4.
arsenal/forensics/stego.py - B5-B6; mesaje UTF-8 cu octet nul la sfarsit.
probe/ - generator si toate probele generate pentru laborator.
teste/ - 15 teste locale pentru decodare, erori, GPS, carving si LSB.
rezultate/ - output real text, JSON, gasit.zip si secret.txt.
stego.png - imaginea cu mesajul ascuns.
raport.md - raportul cerut in fisa; raportul Word se livreaza alaturi.

Observatii:
Recunoasterea codarii dupa alfabet este euristica. Un text obisnuit poate
semana cu base64; decoderul nu garanteaza identificarea oricarei intrari.
Un rezultat citibil poate fi inca un strat: continuam pana la un strat
necunoscut, date binare, o repetitie sau limita de 8 pasi.
XOR returneaza toti candidatii imprimabili. Proba are 17; primul este cheia
128, cu mesajul cerut. Challenge-ul este confirmat separat prin hash-ul dat.
Hash-urile sunt cele din proba didactica. Lungimea doar sugereaza algoritmul.
EXIF/GPS sunt valori introduse de generator, nu datele unei fotografii reale.
Semnatura ZIP/docx identifica o familie; continutul arhivei o clarifica.
LSB necesita PNG, aceeasi ordine RGB si terminator nul. Nu accepta NUL in mesaj.
Codul refuza un mesaj prea mare si nu extrage cai arbitrare din arhiva.

Sursa cerintelor: fisa LAB, prezentarea si suportul TP Sesiunea 6 furnizate.
Se predau codul si output-ul text; nu sunt necesare capturi de ecran.
