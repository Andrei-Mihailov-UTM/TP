"""Verificarile intermediare A1-A3 si gruparea optionala."""
import json
from pathlib import Path
from arsenal.privesc.enum import (citeste_linii, nume, suid_constatari,
                                 enumereaza, grupeaza_dupa_risc)


def main():
    director = Path(__file__).parent / "arsenal/privesc/start"
    cai = citeste_linii(director / "suid.txt")
    print("linii SUID:", len(cai))
    nume_unice = {nume(cale) for cale in cai}
    print("SUID distincte:", len(nume_unice))
    suid = suid_constatari(director / "suid.txt")
    mari = [c for c in suid if c["risc"] == "mare"]
    print(len(suid), "SUID,", len(mari), "cu risc mare")
    print(sorted(c["nume"] for c in mari))
    print("Grupare dupa risc:")
    print(json.dumps(grupeaza_dupa_risc(enumereaza(director)), indent=2))


if __name__ == "__main__":
    main()
