"""B5-B6: scrierea si citirea unui mesaj UTF-8 in bitii LSB ai canalelor RGB."""
import argparse
from pathlib import Path
from PIL import Image


def ascunde(cale, mesaj, destinatie):
    if '\0' in mesaj:
        raise ValueError('Mesajul nu poate contine terminatorul nul.')
    if Path(destinatie).suffix.lower() != '.png':
        raise ValueError('Rezultatul trebuie salvat ca PNG.')
    with Image.open(cale) as sursa:
        imagine = sursa.convert('RGB')
    canale = bytearray(imagine.tobytes())
    date = mesaj.encode('utf-8') + b'\0'
    biti = ''.join(f'{octet:08b}' for octet in date)
    if len(biti) > len(canale):
        raise ValueError('Mesajul nu incape in imagine.')
    schimbate = 0
    for pozitie, bit in enumerate(biti):
        valoare = (canale[pozitie] & 254) | int(bit)
        schimbate += valoare != canale[pozitie]
        canale[pozitie] = valoare
    rezultat = Image.frombytes('RGB', imagine.size, bytes(canale))
    rezultat.save(destinatie, format='PNG')
    return {'octeti_mesaj': len(date) - 1, 'biti_scrisi': len(biti),
            'canale_schimbate': schimbate, 'capacitate_octeti': len(canale) // 8 - 1}


def dezvaluie(cale):
    with Image.open(cale) as imagine:
        canale = imagine.convert('RGB').tobytes()
    mesaj = bytearray()
    for pozitie in range(0, len(canale) - 7, 8):
        octet = 0
        for canal in canale[pozitie:pozitie + 8]:
            octet = (octet << 1) | (canal & 1)
        if octet == 0:
            return mesaj.decode('utf-8')
        mesaj.append(octet)
    raise ValueError('Nu am gasit terminatorul mesajului.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    comenzi = parser.add_subparsers(dest='comanda', required=True)
    scriere = comenzi.add_parser('ascunde')
    scriere.add_argument('imagine')
    scriere.add_argument('mesaj')
    scriere.add_argument('destinatie')
    citire = comenzi.add_parser('dezvaluie')
    citire.add_argument('imagine')
    argumente = parser.parse_args()
    try:
        if argumente.comanda == 'ascunde':
            print(ascunde(argumente.imagine, argumente.mesaj, argumente.destinatie))
        else:
            print(dezvaluie(argumente.imagine))
    except (OSError, ValueError) as eroare:
        parser.exit(1, f'Eroare: {eroare}\n')


if __name__ == '__main__':
    main()
