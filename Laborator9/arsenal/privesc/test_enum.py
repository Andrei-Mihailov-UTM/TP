import json
import subprocess
import sys
from pathlib import Path

import pytest
from arsenal.privesc.enum import (citeste_linii, suid_constatari,
                                 sudo_constatari, cron_constatari,
                                 enumereaza, utilizatori_implicati,
                                 filtreaza_risc, grupeaza_dupa_risc)

START = Path(__file__).with_name("start")
RADACINA = Path(__file__).resolve().parents[2]


def test_linii_curate_pastreaza_dublurile(tmp_path):
    fisier = tmp_path / "linii.txt"
    fisier.write_text("  # comentariu\n\n /bin/cp \n/bin/cp\n", encoding="utf-8")
    assert citeste_linii(fisier) == ["/bin/cp", "/bin/cp"]


def test_deduplicarea_se_face_dupa_cale(tmp_path):
    fisier = tmp_path / "suid.txt"
    fisier.write_text("/usr/bin/find\n/bin/find\n/bin/find\n", encoding="utf-8")
    rezultat = suid_constatari(fisier)
    assert [r["cale"] for r in rezultat] == ["/bin/find", "/usr/bin/find"]
    assert all(r["risc"] == "mare" for r in rezultat)


def test_sudo_pastreaza_dreptul_dupa_separator():
    rezultat = sudo_constatari(START / "sudo.txt")
    assert rezultat[0] == {"user": "ana", "drept": "(ALL) NOPASSWD: /usr/bin/vim.basic", "risc": "mare"}
    assert rezultat[1]["risc"] == "normal"


def test_cron_taburi_si_comanda_compusa():
    rezultat = cron_constatari(START / "crontab.txt")
    assert rezultat[0] == {"user": "root", "comanda": "cd / && run-parts --report /etc/cron.hourly"}
    assert rezultat[-1]["user"] == "www-data"


def test_cron_incomplet(tmp_path):
    fisier = tmp_path / "cron.txt"
    fisier.write_text("* * * * * root\n", encoding="utf-8")
    with pytest.raises(ValueError, match="incompleta"):
        cron_constatari(fisier)


def test_filtrarea_si_reuniunea():
    raport = enumereaza(START)
    assert utilizatori_implicati(raport) == {"ana", "root", "www-data"}
    filtrat = filtreaza_risc(raport, "mare")
    assert [len(filtrat[c]) for c in ["suid", "sudo", "cron"]] == [4, 2, 0]
    assert len(raport["suid"]) == 13  # Filtrul nu modifica raportul initial.
    grupe = grupeaza_dupa_risc(raport)
    assert len(grupe["mare"]) == 6
    assert len(grupe["normal"]) == 13


def test_json_curat_fara_scriere(tmp_path):
    iesire = tmp_path / "nu_se_scrie.json"
    rezultat = subprocess.run([sys.executable, "-m", "arsenal.privesc.enum", str(START),
                              "--json", "--iesire", str(iesire)],
                             cwd=RADACINA, capture_output=True, text=True)
    assert rezultat.returncode == 0
    assert json.loads(rezultat.stdout) == enumereaza(START)
    assert not rezultat.stderr
    assert not iesire.exists()


def test_fisier_lipsa_mesaj_clar(tmp_path):
    rezultat = subprocess.run([sys.executable, "-m", "arsenal.privesc.enum", str(tmp_path)],
                             cwd=RADACINA, capture_output=True, text=True)
    assert rezultat.returncode == 2
    assert "Eroare:" in rezultat.stderr
    assert "Traceback" not in rezultat.stderr
