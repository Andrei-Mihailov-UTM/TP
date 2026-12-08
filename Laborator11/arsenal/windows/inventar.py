"""Inventar de procese si evenimente Windows, modelate ca obiecte."""

import argparse
import json
from dataclasses import dataclass, asdict
from pathlib import Path

CAI_SUSPECTE = ("\\Temp\\", "\\Roaming\\")
SUSPECTE_ID = {4625, 1102, 7045}


@dataclass
class Proces:
    pid: int
    nume: str
    user: str
    cale: str

    def e_suspect(self):
        cale = self.cale.replace("/", "\\").lower()
        return any(fragment.lower() in cale for fragment in CAI_SUSPECTE)


@dataclass
class Eveniment:
    id: int
    nivel: str
    sursa: str
    cont: str
    mesaj: str

    def e_suspect(self):
        return self.id in SUSPECTE_ID or self.nivel.lower() == "critical"

    def explica(self):
        explicatii = {
            4625: "Autentificare esuata; posibil brute force la repetare.",
            1102: "Jurnalul de audit a fost sters.",
            7045: "A fost instalat un serviciu nou.",
        }
        if self.id in explicatii:
            return explicatii[self.id]
        if self.nivel.lower() == "critical":
            return "Eveniment cu nivel critic."
        return "Eveniment fara regula speciala in acest exercitiu."


def procese_din_json(cale):
    with open(cale, encoding="utf-8-sig") as fisier:
        return [Proces(**date) for date in json.load(fisier)]


def evenimente_din_json(cale):
    with open(cale, encoding="utf-8-sig") as fisier:
        return [Eveniment(**date) for date in json.load(fisier)]


@dataclass
class Inventar:
    procese: list

    @classmethod
    def din_json(cls, cale):
        return cls(procese_din_json(cale))

    def __len__(self):
        return len(self.procese)

    def suspecte(self):
        return [proces for proces in self.procese if proces.e_suspect()]

    def pe_user(self):
        grupe = {}
        for proces in self.procese:
            grupe.setdefault(proces.user, []).append(proces.nume)
        return grupe

    def scor(self, evenimente):
        return len(self.suspecte()) + sum(1 for e in evenimente if e.e_suspect())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capturi", type=Path)
    parser.add_argument("--json", action="store_true")
    argumente = parser.parse_args()
    try:
        inv = Inventar.din_json(argumente.capturi / "procese.json")
        evenimente = evenimente_din_json(argumente.capturi / "evenimente.json")
    except (OSError, ValueError, TypeError) as eroare:
        parser.exit(2, f"Eroare la citirea capturilor: {eroare}\n")
    alarma = [e for e in evenimente if e.e_suspect()]
    suspecte = inv.suspecte()
    if argumente.json:
        raport = {"procese_suspecte": [asdict(p) for p in suspecte],
                  "evenimente_alarma": [asdict(e) for e in alarma]}
        print(json.dumps(raport, indent=2, ensure_ascii=False))
        return
    print(f"Procese: {len(inv)} | suspecte: {len(suspecte)}")
    for p in suspecte:
        print(f"  [{p.pid}] {p.nume}  ({p.user})  {p.cale}")
    print(f"Evenimente: {len(evenimente)} | alarma: {len(alarma)}")
    for e in alarma:
        print(f"  {e.id} [{e.nivel}] {e.cont}: {e.mesaj}")


if __name__ == "__main__":
    main()
