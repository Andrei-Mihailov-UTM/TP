"""Compara capturile SUID cu baza de referinta."""

import argparse
import json
from pathlib import Path
from arsenal.privesc.enum import citeste_linii, nume, GTFO


def cai(fisier):
    return set(citeste_linii(fisier))


def compara(baza, acum):
    noi = acum - baza
    risc = {nume(cale): "mare" if nume(cale) in GTFO else "normal"
            for cale in sorted(noi)}
    periculoase = [cale for cale in sorted(noi) if nume(cale) in GTFO]
    return {"baza": len(baza), "acum": len(acum), "noi": sorted(noi),
            "risc": risc, "periculoase": periculoase}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capturi", type=Path)
    parser.add_argument("--json", action="store_true")
    argumente = parser.parse_args()
    try:
        baza = cai(argumente.capturi / "baza_suid.txt")
        acum = cai(argumente.capturi / "suid.txt")
    except OSError as eroare:
        parser.exit(2, f"Eroare: {eroare}\n")
    raport = compara(baza, acum)
    if argumente.json:
        print(json.dumps(raport, indent=2, ensure_ascii=False))
        return
    print("baza:", raport["baza"], " acum:", raport["acum"])
    print(len(raport["noi"]), "SUID noi fata de sistemul curat")
    for cale in raport["noi"]:
        print(" ", cale)
    print("periculoase NOI:", raport["periculoase"])


if __name__ == "__main__":
    main()
