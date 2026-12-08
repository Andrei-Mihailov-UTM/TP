"""Detecteaza adresele cu un numar de esecuri peste pragul ales."""

import argparse
import json
from arsenal.aparare.parse_auth import citeste_esecuri, pe_ip


def suspecti(counts, prag=10):
    if prag < 1:
        raise ValueError(f"prag invalid: {prag} (cel putin 1)")
    rezultat = [(ip, n) for ip, n in counts.items() if n >= prag]
    rezultat.sort(key=lambda element: element[1], reverse=True)
    return rezultat


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log")
    parser.add_argument("--prag", type=int, default=10)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--top", type=int)
    argumente = parser.parse_args()
    try:
        suspecti({}, argumente.prag)
        if argumente.top is not None and argumente.top < 1:
            raise ValueError("top invalid (cel putin 1)")
    except ValueError as eroare:
        parser.error(str(eroare))
    esecuri = citeste_esecuri(argumente.log)
    counts = pe_ip(esecuri)
    sus = suspecti(counts, argumente.prag)
    adrese = [(ip, n) for ip, n in counts.most_common(argumente.top)]
    if argumente.json:
        raport = {"esecuri": esecuri, "pe_ip": dict(adrese), "suspecti": sus}
        print(json.dumps(raport, indent=2, ensure_ascii=False))
        return
    print("Esecuri de autentificare:", len(esecuri))
    for ip, n in adrese:
        print(f"  {ip}: {n}")
    print(f"Suspecti (prag {argumente.prag}):")
    for ip, n in sus:
        print(f"  {ip}  ({n} incercari)  BRUTE FORCE")


if __name__ == "__main__":
    main()
