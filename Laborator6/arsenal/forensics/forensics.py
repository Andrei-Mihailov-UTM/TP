"""B1-B4: semnaturi, strings, metadate EXIF/GPS si extragerea ZIP."""
import argparse
import io
import json
from pathlib import Path
import re
import zipfile
from PIL import Image, ExifTags


def tip_real(cale):
    with open(cale, 'rb') as fisier:
        cap = fisier.read(8)
    for semnatura, tip in [(b'%PDF', 'pdf'), (b'\x89PNG\r\n\x1a\n', 'png'),
                           (b'\xff\xd8', 'jpeg'), (b'PK\x03\x04', 'zip/docx')]:
        if cap.startswith(semnatura):
            return tip
    return 'necunoscut: ' + cap.hex()


def extrage_siruri(cale):
    return [sir.decode('ascii') for sir in re.findall(rb'[ -~]{4,}', Path(cale).read_bytes())]


def grade_zecimale(coordonata, emisfera):
    grade, minute, secunde = map(float, coordonata)
    valoare = grade + minute / 60 + secunde / 3600
    return -valoare if emisfera in ('S', 'W') else valoare


def citeste_metadate(cale):
    with Image.open(cale) as imagine:
        exif = imagine.getexif()
        metadate = {ExifTags.TAGS.get(numar, str(numar)): str(valoare)
                    for numar, valoare in exif.items() if numar != 34853}
        gps = exif.get_ifd(34853) if 34853 in exif else {}
    coordonate = None
    if all(numar in gps for numar in (1, 2, 3, 4)):
        coordonate = {'latitudine': grade_zecimale(gps[2], gps[1]),
                      'longitudine': grade_zecimale(gps[4], gps[3])}
    return {'exif': metadate, 'gps': coordonate}


def extrage_arhiva(cale, destinatie):
    date = Path(cale).read_bytes()
    pozitie = date.find(b'PK\x03\x04')
    if pozitie == -1:
        raise ValueError('Nu am gasit semnatura ZIP.')
    continut = date[pozitie:]
    with zipfile.ZipFile(io.BytesIO(continut)) as arhiva:
        if arhiva.testzip() is not None:
            raise ValueError('Arhiva are un fisier cu CRC incorect.')
        # Citim fisierul cerut, fara extractall sau cai venite din arhiva.
        secret = arhiva.read('secret.txt')
        nume = arhiva.namelist()
    destinatie = Path(destinatie)
    destinatie.mkdir(parents=True, exist_ok=True)
    (destinatie / 'gasit.zip').write_bytes(continut)
    (destinatie / 'secret.txt').write_bytes(secret)
    return {'pozitie_zip': pozitie, 'fisiere': nume, 'secret': secret.decode('utf-8').strip()}


def main():
    baza = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--probe', type=Path, default=baza / 'probe')
    parser.add_argument('--iesire', type=Path, default=baza / 'rezultate')
    argumente = parser.parse_args()
    try:
        poza = argumente.probe / 'foto.jpg'
        ascuns = argumente.probe / 'ascuns.png'
        raport = {'tipuri': {cale.name: tip_real(cale) for cale in (poza, ascuns)},
                  'siruri': extrage_siruri(ascuns), 'metadate': citeste_metadate(poza),
                  'carving': extrage_arhiva(ascuns, argumente.iesire)}
        raport['tipuri']['gasit.zip'] = tip_real(argumente.iesire / 'gasit.zip')
        text = json.dumps(raport, ensure_ascii=False, indent=2)
        (argumente.iesire / 'forensics.json').write_text(text + '\n', encoding='utf-8')
        print(text)
    except (OSError, ValueError, zipfile.BadZipFile, KeyError) as eroare:
        parser.exit(1, f'Eroare: {eroare}\n')


if __name__ == '__main__':
    main()
