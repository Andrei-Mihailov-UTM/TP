"""Citeste esecurile de autentificare si le numara pe IP."""

import argparse
import re
import sys
from collections import Counter

TIPAR = re.compile(r"Failed password for (?:invalid user )?(\S+) from (\S+) port")


def esec(linie):
    m = TIPAR.search(linie)
    if m is None:
        return None
    return m.group(1), m.group(2)


def citeste_esecuri(cale):
    esecuri = []
    try:
        fisier = open(cale, encoding="utf-8")
    except FileNotFoundError:
        print("nu gasesc", cale, file=sys.stderr)
        return esecuri
    with fisier:
        for linie in fisier:
            rezultat = esec(linie)
            if rezultat is not None:
                esecuri.append({"user": rezultat[0], "ip": rezultat[1]})
    return esecuri


def pe_ip(esecuri):
    return Counter(e["ip"] for e in esecuri)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log")
    argumente = parser.parse_args()
    esecuri = citeste_esecuri(argumente.log)
    print("Esecuri de autentificare:", len(esecuri))
    for ip, n in pe_ip(esecuri).most_common():
        print(f"  {ip}: {n}")


if __name__ == "__main__":
    main()
