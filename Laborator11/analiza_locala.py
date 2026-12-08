"""Citeste exportul real si afiseaza numai rezultate agregate."""

import argparse
import json
from arsenal.windows.inventar import Inventar


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("procese")
    argumente = parser.parse_args()
    inv = Inventar.din_json(argumente.procese)
    raport = {
        "procese": len(inv),
        "suspecte_dupa_cale": len(inv.suspecte()),
        "fara_cale_disponibila": sum(1 for p in inv.procese if not p.cale),
        "fara_user_disponibil": sum(1 for p in inv.procese if not p.user),
    }
    print(json.dumps(raport, indent=2))


if __name__ == "__main__":
    main()
