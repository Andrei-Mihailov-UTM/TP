"""Ruleaza separat cele doua lucrari si salveaza rezultatele reale."""

import json
import os
from pathlib import Path
import subprocess
import sys

RADACINA = Path(__file__).resolve().parent


def main():
    rezultate = RADACINA / "rezultate"
    rezultate.mkdir(exist_ok=True)
    comenzi = [
        ("A1_tip", RADACINA, ["-c", "from arsenal.forensics.amprente import tip; "
                             r"print(tip(b'\x89PNG\r\n'), tip(b'%PDF-1.4'), tip(b'text'))"], 0),
        ("A2_A3_scanare", RADACINA, ["-m", "arsenal.forensics.amprente", "arsenal/forensics/probe"], 0),
        ("A4_pytest", RADACINA, ["-m", "pytest", "-q", "-p", "no:cacheprovider",
                                "arsenal/forensics/test_amprente.py"], 0),
        ("teste_suplimentare", RADACINA, ["-m", "pytest", "-q", "-p", "no:cacheprovider",
                                         "arsenal/forensics/test_suplimentar.py"], 0),
        ("B_final", RADACINA / "reparare", ["-m", "pytest", "-q", "-p", "no:cacheprovider"], 0),
        ("optional_generator", RADACINA, ["-c", "from arsenal.forensics.amprente import amprente_lenes, scaneaza; "
                                         "p = 'arsenal/forensics/probe'; "
                                         "print('rezultate egale:', list(amprente_lenes(p)) == scaneaza(p)); "
                                         "print(list(amprente_lenes(p)))"], 0),
        ("folder_lipsa", RADACINA, ["-m", "arsenal.forensics.amprente", "inexistent"], 2),
    ]
    mediu = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
    executii = []
    for nume, director, argumente, cod_asteptat in comenzi:
        proces = subprocess.run([sys.executable, *argumente], cwd=director,
                                capture_output=True, text=True, encoding="utf-8", env=mediu)
        comanda = subprocess.list2cmdline(["python", *argumente])
        jurnal = (f"Director: {director.relative_to(RADACINA)}\n{comanda}\n\nSTDOUT:\n" +
                  proces.stdout + "\nSTDERR:\n" + proces.stderr +
                  f"\nCod de iesire: {proces.returncode}\n")
        with open(rezultate / f"{nume}.txt", "w", encoding="utf-8") as fisier:
            fisier.write(jurnal)
        corect = proces.returncode == cod_asteptat
        executii.append({"nume": nume, "comanda": comanda, "cod": proces.returncode,
                         "cod_asteptat": cod_asteptat, "verificare_reusita": corect})
        print(nume, "OK" if corect else "NEFINALIZAT", f"(cod {proces.returncode})")
    complet = all(e["verificare_reusita"] for e in executii)
    with open(rezultate / "executii.json", "w", encoding="utf-8") as fisier:
        json.dump({"python": sys.version.split()[0], "toate_verificarile_trec": complet,
                   "executii": executii}, fisier, indent=2)
    if not complet:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
