"""Executa verificarile lucrarii si salveaza iesirile reale."""

import json
import os
from pathlib import Path
import subprocess
import sys

RADACINA = Path(__file__).resolve().parent
LOG = "arsenal/aparare/start/auth.log"


def main():
    rezultate = RADACINA / "rezultate"
    rezultate.mkdir(exist_ok=True)
    comenzi = [
        ("A1_A3", ["-c", "from arsenal.aparare.parse_auth import esec, citeste_esecuri, pe_ip; "
                   "print(esec('Failed password for root from 203.0.113.9 port 51230 ssh2')); "
                   "print(esec('<linie stricata fara structura>')); "
                   f"e = citeste_esecuri('{LOG}'); print('esecuri:', len(e)); "
                   "print(pe_ip(e).most_common())"], 0),
        ("A4_rezumat", ["-m", "arsenal.aparare.parse_auth", LOG], 0),
        ("B1_praguri", ["-c", "from arsenal.aparare.detector import suspecti; "
                       "c = {'203.0.113.9': 13, '198.51.100.7': 2}; "
                       "print(suspecti(c)); print(suspecti(c, prag=2))"], 0),
        ("B2_raise", ["-c", "from arsenal.aparare.detector import suspecti; suspecti({}, 0)"], 1),
        ("B3_rezumat", ["-m", "arsenal.aparare.detector", LOG], 0),
        ("B3_prag2", ["-m", "arsenal.aparare.detector", LOG, "--prag", "2"], 0),
        ("B3_json", ["-m", "arsenal.aparare.detector", LOG, "--json"], 0),
        ("B4_pytest", ["-m", "pytest", "-q", "-p", "no:cacheprovider",
                       "arsenal/aparare/test_detector.py"], 0),
        ("toate_testele", ["-m", "pytest", "-q", "-p", "no:cacheprovider", "arsenal/aparare"], 0),
        ("fisier_lipsa", ["-m", "arsenal.aparare.parse_auth", "inexistent.log"], 0),
        ("prag_invalid_cli", ["-m", "arsenal.aparare.detector", LOG, "--prag", "0"], 2),
        ("optional_top", ["-m", "arsenal.aparare.detector", LOG, "--top", "1"], 0),
    ]
    executii = []
    mediu = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
    for nume, argumente, cod_asteptat in comenzi:
        proces = subprocess.run([sys.executable, *argumente], cwd=RADACINA,
                                capture_output=True, text=True, encoding="utf-8", env=mediu)
        comanda = subprocess.list2cmdline(["python", *argumente])
        jurnal = (comanda + "\n\nSTDOUT:\n" + proces.stdout +
                  "\nSTDERR:\n" + proces.stderr + f"\nCod de iesire: {proces.returncode}\n")
        (rezultate / f"{nume}.txt").write_text(jurnal, encoding="utf-8")
        assert proces.returncode == cod_asteptat, jurnal
        if nume == "B3_json":
            raport = json.loads(proces.stdout)
            assert len(raport["esecuri"]) == 15
            assert raport["pe_ip"] == {"203.0.113.9": 13, "198.51.100.7": 2}
            assert raport["suspecti"] == [["203.0.113.9", 13]]
            (rezultate / "raport.json").write_text(proces.stdout, encoding="utf-8")
        executii.append({"nume": nume, "comanda": comanda, "cod": proces.returncode,
                         "cod_asteptat": cod_asteptat})
        print(nume, "OK", f"(cod {proces.returncode})")
    (rezultate / "executii.json").write_text(
        json.dumps({"python": sys.version.split()[0], "executii": executii},
                   indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
