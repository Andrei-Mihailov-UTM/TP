# Lucrarea practică 6

Andrei Mihailov, SI-262


## Scopul și organizarea lucrării

În această lucrare am construit un decoder și două unelte pentru analiza fișierelor și steganografie. Am desfăcut un mesaj codat în straturi, am căutat cheia unui XOR și parolele unor hash-uri, apoi am extras metadate și o arhivă ascunsă într-o imagine. La final am ascuns și am recuperat un mesaj prin LSB.

Am folosit exclusiv probele create de scriptul pregateste.py oferit pentru laborator. Fotografia, metadatele și mesajele sunt generate pentru exerciții. Nu am analizat fotografii personale sau fișierele altor persoane.

| Cerință | Fișier și rezultat |
| --- | --- |
| A1 | demonstratie.py: text, octeți și hex |
| A2–A4 | decode.py: recunoaștere și decodare în straturi |
| A5–A7 | decode.py: XOR, dicționar, argparse și fisa.json |
| B1–B4 | forensics.py: semnături, strings, EXIF/GPS, ZIP |
| B5–B6 | stego.py: ascundere și dezvăluire; stego.png |
| Opțional | demonstratie.py: base64, XOR și verificare MD5 |
| Verificare | 15 teste în teste/; jurnale în rezultate/ |

Mediul folosit a fost Windows, Python 3.12.14 și Pillow 13.0.0. Generatorul profesorului a fost păstrat fără modificări. Execuțiile au avut loc la 30 noiembrie 2026; comenzile, momentele și codurile de ieșire sunt salvate în rezultate/executii.json.

Codarea schimbă reprezentarea datelor și nu cere o cheie pentru revenire. XOR folosește o cheie. Hash-ul este o amprentă: pentru a găsi parola am calculat amprentele cuvintelor din dicționar și le-am comparat cu țintele.


## Lucrarea A  Text și straturi de codare

La A1 am convertit șirul Salut în bytes. Indexarea lui a întors numărul 83 pentru primul octet. Metoda hex() a produs 53616c7574, iar bytes.fromhex() a refăcut mesajul.

```text
A1: b'Salut' primul octet: 83
Hex: 53616c7574 refacut: b'Salut'
```

Funcția ghici_strat verifică întâi secvențele URL %xx, apoi hexul cu lungime pară, apoi alfabetul base64 și lungimea sa. Funcția desfa întoarce tipul și octeții rezultați. Pentru base64 am activat validate=True, iar pentru URL am folosit unquote_to_bytes ca să păstrez și valori care nu sunt text UTF-8.

```text
def desfa(text):
    strat = ghici_strat(text)
    if strat == 'url':
        return strat, unquote_to_bytes(text)
    if strat == 'hex':
        return strat, bytes.fromhex(text)
    # Ramura base64 valideaza sirul inainte de decodare.
```

În proba mesaj.txt, primele două rezultate sunt încă texte codate. O oprire imediat ce rezultatul este imprimabil ar lăsa mesajul nedescifrat. De aceea am continuat recunoașterea până când nu mai există un strat recunoscut, apar date binare, se repetă rezultatul sau se ating opt pași.

```text
Straturi: base64 -> base64 -> hex
Mesaj: FLAG{straturi_de_encoding}
```

Clasificarea după formă rămâne o presupunere. De exemplu, un cuvânt poate folosi numai caractere din alfabetul base64. Decoderul nu poate decide sigur sensul fiecărui șir; pașii și rezultatul hex sunt păstrate în fișa JSON pentru verificare.


## Lucrarea A  XOR și hash-uri

Pentru xor.bin am încercat toate cheile de la 0 la 255. Fiecare cheie a fost aplicată fiecărui octet cu operatorul ^. Am păstrat rezultatele în care toți octeții se află între 32 și 126.

```text
for cheie in range(256):
    clar = bytes(octet ^ cheie for octet in date)
    if citibil(clar):
        variante.append({'cheie': cheie,
                         'rezultat': clar.decode('ascii')})
```

Au rezultat 17 candidați imprimabili. Primul are cheia 128, adică 0x80, și conține mesajul coerent de mai jos. Prin urmare, faptul că un rezultat este imprimabil nu demonstrează singur că este corect. Fișierul xor.json păstrează toți candidații.

```text
Cheie: 128 (0x80)
Un singur octet tine tot secretul... gaseste-l!
FLAG{xor_un_octet}
```

Pentru A6 am analizat toate cele cinci hash-uri din probă. Lungimea de 32 de caractere hex sugerează MD5 în acest exercițiu; nu identifică universal un algoritm. Funcția permite și SHA-1 sau SHA-256, în funcție de lungime. Confirmarea este egalitatea dintre hash-ul calculat și țintă.

| Hash MD5 | Parolă găsită |
| --- | --- |
| 5f4dcc3b5aa765d61d8327deb882cf99 | password |
| 8621ffdbc5698829397d97767ac13db3 | dragon |
| d8578edf8458ce06fbc5bb76a58c5ca4 | qwerty |
| 0d107d09f5bbe40cade3de5c71e9e9b7 | letmein |
| d0763edaa9d9bd2a9516280e9044d885 | monkey |

Toate parolele sunt în wordlist.txt, lista didactică furnizată. Dacă parola nu apare în listă, funcția întoarce None; nu declară că a inversat hash-ul și nu inventează o parolă.


## Lucrarea A  Interfața și fișa rezultatului

Programul primește un șir direct sau o cale împreună cu --fisier. Opțiunea --xor încearcă cheile după desfacerea straturilor. Opțiunea --dictionar activează căutarea hash-urilor, iar --iesire permite salvarea separată a fiecărei analize.

```text
python arsenal/forensics/decode.py "U2FsdXQ="
python arsenal/forensics/decode.py probe/mesaj.txt --fisier
python arsenal/forensics/decode.py probe/xor.bin --fisier \
  --xor --iesire rezultate/xor.json
python arsenal/forensics/decode.py probe/hashuri.txt --fisier \
  --dictionar probe/wordlist.txt --iesire rezultate/hashuri.json
```

În PowerShell comenzile se scriu pe o singură linie, fără bara de continuare din exemplul de mai sus. Comenzile complete sunt în README.txt. Fișa implicită se salvează lângă decode.py, în arsenal/forensics/fisa.json.

```text
{
  "strat": ["base64", "base64", "hex"],
  "rezultat": "FLAG{straturi_de_encoding}",
  "oprire": "niciun strat recunoscut"
}
```

Fragmentul de mai sus arată câmpurile principale. Fișierul complet conține și lista pașilor, numărul de octeți și reprezentările hex. Pentru XOR se păstrează lista candidaților, iar pentru hash-uri algoritmul presupus și parola găsită.

Erorile de citire și intrările invalide sunt afișate cu un mesaj scurt și un cod de ieșire diferit de zero. Importarea modulului nu pornește automat analiza, deoarece apelul main() este protejat de condiția __name__ == "__main__".


## Lucrarea B  Semnături și metadate

La B1 am citit primii opt octeți ai fișierului în modul rb. Semnătura a identificat foto.jpg drept JPEG și ascuns.png drept PNG. Arhiva recuperată are semnătura ZIP/docx; extensiile bazate pe ZIP se disting prin conținut, nu numai prin primii octeți.

| Fișier | Tip identificat |
| --- | --- |
| foto.jpg | jpeg |
| ascuns.png | png |
| gasit.zip | zip/docx, arhivă cu secret.txt |

Pentru B2 am căutat secvențe ASCII imprimabile de cel puțin patru octeți, cu expresia rb"[ -~]{4,}". Pe lângă marcajele PNG IHDR, IDAT și IEND, au apărut numele secret.txt și textul FLAG{ascuns_prin_carving}. Acestea au indicat existența datelor adăugate imaginii.

La B3 am citit EXIF cu Pillow și am tradus identificatorii folosind ExifTags.TAGS. Blocul GPS a fost citit separat prin get_ifd(34853). Valorile de mai jos provin din generator, nu dovedesc modelul unui telefon sau locul în care a fost făcută o fotografie reală.

| Metadată | Valoare |
| --- | --- |
| Make | Apple |
| Model | iPhone 13 |
| DateTime | 2026:09:14 10:30:00 |
| Latitudine | 47.0166666667 N |
| Longitudine | 28.8575 E |

Conversia folosește grade + minute/60 + secunde/3600. Pentru emisferele S și W semnul devine negativ. În această probă, 47° 1′ 0″ N înseamnă 47.0166666667, iar 28° 51′ 27″ E înseamnă 28.8575. Dacă EXIF sau GPS lipsește, rezultatul GPS este null.


## Lucrarea B  Arhiva ascunsă și LSB

La B4 am căutat semnătura PK\x03\x04 în ascuns.png. Arhiva începe la poziția 782, numărând primul octet ca poziția zero. Am salvat octeții de la această poziție în rezultate/gasit.zip, am verificat arhiva și am citit secret.txt.

```text
pozitie_zip: 782
fisiere: [secret.txt]
secret: FLAG{ascuns_prin_carving}
```

La B5 am convertit fotografia la RGB și am parcurs canalele în ordinea R, G, B. Mesajul este codificat UTF-8, urmat de un octet nul care marchează sfârșitul. Fiecare bit al mesajului înlocuiește ultimul bit al unui canal.

```text
date = mesaj.encode('utf-8') + b'\0'
biti = ''.join(f'{octet:08b}' for octet in date)
for pozitie, bit in enumerate(biti):
    canale[pozitie] = (canale[pozitie] & 254) | int(bit)
```

Rezultatul este stego.png. Am verificat capacitatea înainte de scriere și am refuzat mesajele cu NUL în interior. Un JPEG recomprimat poate altera biții, de aceea ieșirea trebuie să fie PNG.

| Măsurare | Rezultat |
| --- | --- |
| Mesaj | FLAG{ascuns_in_pixeli} |
| Lungime UTF-8 | 22 octeți, plus terminatorul |
| Biți scriși | 184 |
| Capacitate utilă | 115199 octeți |
| Canale modificate | 88 |
| Diferență maximă față de RGB original | 1 unitate pe canal |

La B6 am citit canal & 1 în aceeași ordine, am grupat câte opt biți și am refăcut octeții până la primul zero. Mesajul recuperat a fost exact FLAG{ascuns_in_pixeli}. Fără terminator, funcția raportează o eroare.


## Exercițiul opțional și testarea

challenge.bin conține un strat base64 peste date XOR. După decodarea base64 am încercat cele 256 de chei, apoi am comparat MD5-ul candidaților cu valoarea din challenge_hint.txt. A rămas un singur candidat confirmat.

```text
Strat exterior: base64
Cheie XOR: 128 (0x80)
Mesaj: FLAG{lant_complet_despicat}
MD5: 8c4eb02d9dcef7d0ff91d8e4c7fea91b
```

Am rulat 15 teste locale cu unittest. Testele verifică rezultate cunoscute și situații în care programul trebuie să refuze datele sau să păstreze ambiguitatea.

| Grup | Cazuri verificate |
| --- | --- |
| Decodare | Base64, hex, URL cu octet non-UTF-8, ordinea recunoașterii |
| Straturi | Rezultate intermediare citibile și limita buclei |
| XOR și hash | Mai mulți candidați, MD5/SHA-1/SHA-256, parolă absentă |
| Fișiere | Extensie falsă, GPS S/W, EXIF absent, ZIP absent |
| LSB | Text cu diacritice, diferență maximă 1, capacitate, NUL, format, terminator |

```text
python -m unittest discover -s teste -v
Ran 15 tests in 0.192s
OK
```

Jurnalul integral este în rezultate/teste.txt. Generatorul, decoderul, analiza fișierelor, ascunderea, dezvăluirea și demonstrația au terminat cu cod de ieșire 0. Fișierul rezultate/executii.json păstrează separat fiecare comandă.

Observația principală este că un criteriu simplu trebuie verificat: textul citibil poate fi încă o codare, iar un candidat XOR imprimabil poate fi greșit. În exercițiul opțional, hash-ul oferit a permis confirmarea exactă a candidatului.


## Rularea proiectului și concluzii

Proiectul se rulează din directorul Laborator6. Se creează un mediu virtual și se instalează Pillow din requirements.txt. Instrucțiunile complete, în ordinea corectă, sunt în README.txt. Probele și rezultatele sunt incluse, astfel încât analiza să poată fi verificată și fără regenerarea probelor.

```text
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe probe/pregateste.py
.venv\Scripts\python.exe -m unittest discover -s teste -v
```

În Linux se folosește .venv/bin/python. Scriptul generator rescrie numai fișierele sale din probe/. Analizele nu necesită acces la internet. Raportul Markdown, fișa JSON, arhiva recuperată, mesajul extras și imaginea stego.png se află în proiect, alături de cod și output.

În urma lucrării am exersat lucrul cu bytes, expresii regulate și operatori pe biți. Am separat recunoașterea formatului de decodare și am construit funcții reutilizabile. Citirea EXIF și extragerea arhivei au arătat că un fișier poate conține mai mult decât afișează vizualizatorul său.

Pentru LSB am verificat atât recuperarea mesajului, cât și diferența dintre canalele imaginilor. Modificarea maximă este de o unitate, dar aceasta nu reprezintă criptare și nu garantează că mesajul nu poate fi detectat. Hash-urile din laborator sunt exemple didactice; găsirea parolelor a fost posibilă deoarece ele existau în dicționarul dat.

Materiale consultate

1. Marius Dumitrașcu, TP, Sesiunea 6 — Informații invizibile, forensics și steganografie. Fișa de laborator, prezentarea și suportul de curs furnizate.

2. Scriptul probe_pregateste.py furnizat pentru generarea probelor de laborator.
