import json
import subprocess
import sys
from pathlib import Path
import pytest
from arsenal.aparare.parse_auth import esec, citeste_esecuri, pe_ip
from arsenal.aparare.detector import suspecti

RADACINA = Path(__file__).resolve().parents[2]


def test_esec_si_invalid_user():
    assert esec("Failed password for root from 1.2.3.4 port 22") == ("root", "1.2.3.4")
    assert esec("Failed password for invalid user ana from ::1 port 22") == ("ana", "::1")
    assert esec("Accepted password for ana from 1.2.3.4 port 22") is None
    assert esec("<linie stricata fara structura>") is None
    assert esec("Failed password for root from") is None


def test_citire_robusta(tmp_path):
    cale = tmp_path / "auth.log"
    cale.write_text("stricat\nFailed password for ana from a port 22\n\n"
                    "Failed password for root from a port 23\n", encoding="utf-8")
    rezultat = citeste_esecuri(cale)
    assert rezultat == [{"user": "ana", "ip": "a"}, {"user": "root", "ip": "a"}]
    assert pe_ip(rezultat) == {"a": 2}


def test_fisier_lipsa(tmp_path, capsys):
    assert citeste_esecuri(tmp_path / "lipsa.log") == []
    iesire = capsys.readouterr()
    assert "nu gasesc" in iesire.err
    assert iesire.out == ""


def test_fisier_gol(tmp_path):
    cale = tmp_path / "gol.log"
    cale.write_text("", encoding="utf-8")
    assert citeste_esecuri(cale) == []
    assert pe_ip([]) == {}
    assert suspecti({}) == []


def test_limita_sortare_si_prag_negativ():
    assert suspecti({"mic": 2, "limita": 10, "mare": 13}) == [("mare", 13), ("limita", 10)]
    assert suspecti({"a": 13}, 14) == []
    with pytest.raises(ValueError):
        suspecti({}, -1)


def test_import_fara_afisare():
    proces = subprocess.run([sys.executable, "-c",
                            "import arsenal.aparare.parse_auth; import arsenal.aparare.detector"],
                           cwd=RADACINA, capture_output=True, text=True)
    assert proces.returncode == 0
    assert proces.stdout == proces.stderr == ""


def test_json_si_top(tmp_path):
    cale = tmp_path / "auth.log"
    cale.write_text("Failed password for root from a port 22\n" * 3 +
                    "Failed password for ana from b port 22\n", encoding="utf-8")
    proces = subprocess.run([sys.executable, "-m", "arsenal.aparare.detector",
                            str(cale), "--json", "--prag", "1", "--top", "1"],
                           cwd=RADACINA, capture_output=True, text=True)
    assert proces.returncode == 0 and not proces.stderr
    raport = json.loads(proces.stdout)
    assert len(raport["esecuri"]) == 4
    assert raport["pe_ip"] == {"a": 3}
    assert raport["suspecti"] == [["a", 3], ["b", 1]]


def test_argumente_invalide():
    for optiuni in [("--prag", "0"), ("--prag", "abc"), ("--top", "0")]:
        proces = subprocess.run([sys.executable, "-m", "arsenal.aparare.detector",
                                "inexistent.log", *optiuni], cwd=RADACINA,
                               capture_output=True, text=True)
        assert proces.returncode == 2
        assert "error:" in proces.stderr
        assert "Traceback" not in proces.stderr
        assert "nu gasesc" not in proces.stderr
