"""Executa sarcinile si salveaza rezultatele reale ale lucrarii."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

RADACINA = Path(__file__).resolve().parent
START = "arsenal/windows/start"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--local", type=Path)
    argumente = parser.parse_args()
    rezultate = RADACINA / "rezultate"
    rezultate.mkdir(exist_ok=True)
    comenzi = [
        ("A1_A2", ["-c", "from arsenal.windows.inventar import Proces; "
                   "p = Proces(3120, 'update.exe', 'ana', "
                   r"r'C:\Users\ana\AppData\Local\Temp\update.exe'); "
                   "print(p.pid, p.nume); print(p); print(p.e_suspect())"], 0),
        ("A3_A4", ["-c", "from arsenal.windows.inventar import procese_din_json, evenimente_din_json; "
                   f"p = procese_din_json('{START}/procese.json'); "
                   f"e = evenimente_din_json('{START}/evenimente.json'); "
                   "print('procese:', len(p)); print('suspecte:', sum(x.e_suspect() for x in p)); "
                   "print('evenimente:', len(e)); print('alarma:', sum(x.e_suspect() for x in e))"], 0),
        ("B1_B2", ["-c", "from arsenal.windows.inventar import Inventar; "
                   f"inv = Inventar.din_json('{START}/procese.json'); "
                   "print('procese:', len(inv)); "
                   r"print('\n'.join(f'  [{p.pid}] {p.nume}  {p.cale}' for p in inv.suspecte())); "
                   "print(inv.pe_user())"], 0),
        ("B3_rezumat", ["-m", "arsenal.windows.inventar", START], 0),
        ("B3_json", ["-m", "arsenal.windows.inventar", START, "--json"], 0),
        ("B4_pytest", ["-m", "pytest", "-q", "-p", "no:cacheprovider",
                       "arsenal/windows/test_inventar.py"], 0),
        ("toate_testele", ["-m", "pytest", "-q", "-p", "no:cacheprovider", "arsenal/windows"], 0),
        ("explicatii_si_scor", ["-c", "from arsenal.windows.inventar import Inventar, evenimente_din_json; "
                               f"inv = Inventar.din_json('{START}/procese.json'); "
                               f"ev = evenimente_din_json('{START}/evenimente.json'); "
                               r"print('\n'.join(f'{e.id}: {e.explica()}' for e in ev if e.e_suspect())); "
                               "print('scor:', inv.scor(ev))"], 0),
        ("capturi_lipsa", ["-m", "arsenal.windows.inventar", "inexistent"], 2),
    ]
    if argumente.local:
        comenzi.append(("inventar_real", ["analiza_locala.py", str(argumente.local.resolve())], 0))
    mediu = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
    executii = []
    for nume, argumente_comanda, cod_asteptat in comenzi:
        proces = subprocess.run([sys.executable, *argumente_comanda], cwd=RADACINA,
                                capture_output=True, text=True, encoding="utf-8", env=mediu)
        afisare = argumente_comanda if nume != "inventar_real" else ["analiza_locala.py", "local/procese.json"]
        comanda = subprocess.list2cmdline(["python", *afisare])
        jurnal = (comanda + "\n\nSTDOUT:\n" + proces.stdout + "\nSTDERR:\n" + proces.stderr +
                  f"\nCod de iesire: {proces.returncode}\n")
        (rezultate / f"{nume}.txt").write_text(jurnal, encoding="utf-8")
        assert proces.returncode == cod_asteptat, jurnal
        if nume == "B3_json":
            raport = json.loads(proces.stdout)
            assert [p["pid"] for p in raport["procese_suspecte"]] == [3120, 3890]
            assert [e["id"] for e in raport["evenimente_alarma"]] == [4625, 4625, 4625, 7045, 1102]
            (rezultate / "raport.json").write_text(proces.stdout, encoding="utf-8")
        if nume == "inventar_real":
            (rezultate / "inventar_real.json").write_text(proces.stdout, encoding="utf-8")
        executii.append({"nume": nume, "comanda": comanda,
                         "cod": proces.returncode, "cod_asteptat": cod_asteptat})
        print(nume, "OK", f"(cod {proces.returncode})")
    (rezultate / "executii.json").write_text(
        json.dumps({"python": sys.version.split()[0], "executii": executii}, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
