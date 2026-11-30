"""Grupeaza datele SUID, sudo si cron din fisierele de laborator."""

import argparse
import json
from pathlib import Path

GTFO = {"find", "vim.basic", "vim", "nmap", "cp", "bash",
        "less", "awk", "python3", "perl"}


def citeste_linii(cale):
    with open(cale, encoding="utf-8") as fisier:
        linii = [linie.strip() for linie in fisier]
    return [linie for linie in linii if linie and not linie.startswith("#")]


def nume(cale):
    return cale.rsplit("/", 1)[-1]


def suid_constatari(cale):
    cai = sorted(set(citeste_linii(cale)))
    return [{"cale": cale, "nume": nume(cale),
             "risc": "mare" if nume(cale) in GTFO else "normal"}
            for cale in cai]


def desparte_regula(linie):
    utilizator, drept = linie.split(" : ", 1)
    return utilizator.strip(), drept.strip()


def sudo_constatari(cale):
    constatari = []
    for linie in citeste_linii(cale):
        try:
            utilizator, drept = desparte_regula(linie)
        except ValueError:
            raise ValueError(f"Regula sudo invalida: {linie}") from None
        constatari.append({"user": utilizator, "drept": drept,
                           "risc": "mare" if "NOPASSWD" in drept else "normal"})
    return constatari


def cron_constatari(cale):
    constatari = []
    for linie in citeste_linii(cale):
        campuri = linie.split()
        if len(campuri) < 7:
            raise ValueError(f"Linie cron incompleta: {linie}")
        constatari.append({"user": campuri[5],
                           "comanda": " ".join(campuri[6:])})
    return constatari


def enumereaza(d):
    director = Path(d)
    return {"suid": suid_constatari(director / "suid.txt"),
            "sudo": sudo_constatari(director / "sudo.txt"),
            "cron": cron_constatari(director / "crontab.txt")}


def utilizatori_implicati(raport):
    return ({constatare["user"] for constatare in raport["sudo"]}
            | {constatare["user"] for constatare in raport["cron"]})


def filtreaza_risc(raport, risc):
    return {categorie: [constatare for constatare in lista
                        if constatare.get("risc") == risc]
            for categorie, lista in raport.items()}


def grupeaza_dupa_risc(raport):
    grupe = {}
    for lista in raport.values():
        for constatare in lista:
            risc = constatare.get("risc", "normal")
            denumire = constatare.get("nume", constatare.get("user"))
            grupe.setdefault(risc, []).append(denumire)
    return grupe


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capturi", help="Folderul cu cele trei capturi text")
    parser.add_argument("--json", action="store_true", help="Afiseaza numai JSON")
    parser.add_argument("--risc", choices=["mare"], help="Filtreaza constatarile")
    parser.add_argument("--iesire", type=Path,
                        default=Path(__file__).with_name("enum.json"))
    argumente = parser.parse_args()
    try:
        raport = enumereaza(argumente.capturi)
        if argumente.risc:
            raport = filtreaza_risc(raport, argumente.risc)
        if argumente.json:
            print(json.dumps(raport, indent=2, ensure_ascii=False))
            return
        for categorie, lista in raport.items():
            mari = [c for c in lista if c.get("risc") == "mare"]
            print(f"{categorie}: {len(lista)} gasite, {len(mari)} cu risc mare")
        print("utilizatori implicati:", ", ".join(sorted(utilizatori_implicati(raport))))
        with argumente.iesire.open("w", encoding="utf-8") as fisier:
            json.dump(raport, fisier, indent=2, ensure_ascii=False)
            fisier.write("\n")
        print(f"Raport salvat in {argumente.iesire.name}")
    except (OSError, ValueError) as eroare:
        parser.exit(2, f"Eroare: {eroare}\n")


if __name__ == "__main__":
    main()
