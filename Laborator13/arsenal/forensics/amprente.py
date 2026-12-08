"""Detecteaza tipul fisierelor si calculeaza prefixul SHA-256."""

import argparse
import hashlib
import os

MAGIC = {b"\x89PNG": "PNG", b"%PDF": "PDF", b"PK\x03\x04": "ZIP"}


def tip(head):
    for semnatura, nume in MAGIC.items():
        if head.startswith(semnatura):
            return nume
    return "necunoscut"


def amprenta_fisier(cale):
    with open(cale, "rb") as fisier:
        date = fisier.read()
    return {"nume": os.path.basename(cale), "tip": tip(date[:8]),
            "sha256": hashlib.sha256(date).hexdigest()[:16]}


def scaneaza(folder):
    rezultat = []
    for nume in sorted(os.listdir(folder)):
        cale = os.path.join(folder, nume)
        if os.path.isfile(cale):
            rezultat.append(amprenta_fisier(cale))
    return rezultat


def amprente_lenes(folder):
    for nume in sorted(os.listdir(folder)):
        cale = os.path.join(folder, nume)
        if os.path.isfile(cale):
            yield amprenta_fisier(cale)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder")
    argumente = parser.parse_args()
    try:
        rezultat = scaneaza(argumente.folder)
    except OSError as eroare:
        parser.exit(2, f"Eroare la citirea probelor: {eroare}\n")
    for fisa in rezultat:
        print(f"{fisa['nume']:14} {fisa['tip']:11} {fisa['sha256']}")


if __name__ == "__main__":
    main()
