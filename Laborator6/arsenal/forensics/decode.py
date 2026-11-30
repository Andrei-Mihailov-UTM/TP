"""A1-A7: codari, XOR pe un octet si cautare de hash-uri in dictionar."""
import argparse
import base64
import binascii
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import unquote_to_bytes


def ghici_strat(text):
    """Forma sugereaza o codare; nu dovedeste ce reprezinta sirul."""
    if re.search(r'%[0-9a-fA-F]{2}', text):
        return 'url'
    if text and len(text) % 2 == 0 and re.fullmatch(r'[0-9a-fA-F]+', text):
        return 'hex'
    if text and len(text) % 4 == 0 and re.fullmatch(r'[A-Za-z0-9+/]+={0,2}', text):
        return 'base64'
    return 'necunoscut'


def desfa(text):
    strat = ghici_strat(text)
    if strat == 'url':
        return strat, unquote_to_bytes(text)
    if strat == 'hex':
        return strat, bytes.fromhex(text)
    if strat == 'base64':
        try:
            return strat, base64.b64decode(text, validate=True)
        except binascii.Error as eroare:
            raise ValueError('Sir base64 invalid.') from eroare
    return strat, text.encode('utf-8')


def citibil(date):
    return bool(date) and all(32 <= octet < 127 for octet in date)


def desfa_straturi(date, limita=8):
    pasi = []
    vazute = set()
    motiv = 'limita de straturi'
    for _ in range(limita):
        if date in vazute:
            motiv = 'rezultat repetat'
            break
        vazute.add(date)
        try:
            text = date.decode('ascii').strip()
        except UnicodeDecodeError:
            motiv = 'date binare'
            break
        strat, rezultat = desfa(text)
        if strat == 'necunoscut':
            motiv = 'niciun strat recunoscut'
            break
        pasi.append({'strat': strat, 'octeti': len(rezultat),
                     'rezultat_hex': rezultat.hex()})
        date = rezultat
        # Un strat intermediar poate fi si el text imprimabil.
        # Continuam recunoasterea, nu oprim doar pentru ca citibil() este True.
    return date, pasi, motiv


def sparge_xor(date):
    variante = []
    for cheie in range(256):
        clar = bytes(octet ^ cheie for octet in date)
        if citibil(clar):
            variante.append({'cheie': cheie, 'rezultat': clar.decode('ascii')})
    return variante


def algoritm_hash(tinta):
    if not re.fullmatch(r'[0-9a-fA-F]+', tinta):
        raise ValueError('Hash-ul trebuie sa contina numai caractere hex.')
    algoritmi = {32: 'md5', 40: 'sha1', 64: 'sha256'}
    if len(tinta) not in algoritmi:
        raise ValueError('Lungime de hash necunoscuta.')
    return algoritmi[len(tinta)]


def cauta_parola(tinta, cuvinte):
    algoritm = algoritm_hash(tinta)
    for cuvant in cuvinte:
        if hashlib.new(algoritm, cuvant.encode('utf-8')).hexdigest() == tinta.lower():
            return algoritm, cuvant
    return algoritm, None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('intrare', help='sir sau cale de fisier')
    parser.add_argument('--fisier', action='store_true')
    parser.add_argument('--xor', action='store_true', help='incearca XOR dupa decodare')
    parser.add_argument('--dictionar', type=Path, help='lista de parole pentru hash-uri')
    parser.add_argument('--verifica-md5', help='verifica un candidat XOR prin MD5')
    parser.add_argument('--iesire', type=Path, default=Path(__file__).with_name('fisa.json'))
    argumente = parser.parse_args()
    try:
        date = Path(argumente.intrare).read_bytes() if argumente.fisier else argumente.intrare.encode('utf-8')
        if argumente.dictionar:
            cuvinte = argumente.dictionar.read_text(encoding='utf-8').splitlines()
            rezultate = []
            for tinta in date.decode('ascii').splitlines():
                if tinta.strip():
                    algoritm, parola = cauta_parola(tinta.strip(), cuvinte)
                    rezultate.append({'hash': tinta.strip(), 'algoritm_presupus': algoritm, 'parola': parola})
            fisa = {'strat': 'hash', 'rezultat': rezultate}
        else:
            clar, pasi, motiv = desfa_straturi(date)
            fisa = {'strat': [pas['strat'] for pas in pasi], 'pasi': pasi,
                    'rezultat': clar.decode('utf-8', errors='replace'),
                    'rezultat_hex': clar.hex(), 'oprire': motiv}
            if argumente.xor:
                variante = sparge_xor(clar)
                fisa['candidati_xor'] = variante
                if argumente.verifica_md5:
                    variante = [v for v in variante if hashlib.md5(v['rezultat'].encode()).hexdigest() == argumente.verifica_md5.lower()]
                    fisa['md5_confirmat'] = bool(variante)
                # Filtrul ASCII poate da mai multe variante. Nu ascundem ambiguitatea.
                fisa['rezultat'] = variante
        argumente.iesire.parent.mkdir(parents=True, exist_ok=True)
        continut = json.dumps(fisa, ensure_ascii=False, indent=2)
        argumente.iesire.write_text(continut + '\n', encoding='utf-8')
        print(continut)
        print('Fisa salvata:', argumente.iesire)
    except (OSError, ValueError, UnicodeError) as eroare:
        parser.exit(1, f'Eroare: {eroare}\n')


if __name__ == '__main__':
    main()
