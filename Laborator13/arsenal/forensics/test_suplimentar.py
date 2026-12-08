import builtins
from pathlib import Path
import subprocess
import sys
import pytest
from arsenal.forensics import amprente

RADACINA = Path(__file__).resolve().parents[2]


def test_semnaturi_incomplete_si_fisier_gol(tmp_path):
    assert amprente.tip(b"") == "necunoscut"
    assert amprente.tip(b"PK") == "necunoscut"
    assert amprente.tip(b"text%PDF") == "necunoscut"
    cale = tmp_path / "gol.txt"
    cale.write_bytes(b"")
    assert amprente.amprenta_fisier(cale) == {
        "nume": "gol.txt", "tip": "necunoscut", "sha256": "e3b0c44298fc1c14"}


def test_sha256_cunoscut_si_modificare(tmp_path):
    cale = tmp_path / "abc.txt"
    cale.write_bytes(b"abc")
    assert amprente.amprenta_fisier(cale)["sha256"] == "ba7816bf8f01cfea"
    cale.write_bytes(b"abd")
    assert amprente.amprenta_fisier(cale)["sha256"] != "ba7816bf8f01cfea"


def test_tip_independent_de_extensie(tmp_path):
    cale = tmp_path / "gresit.txt"
    cale.write_bytes(b"%PDF-1.4\nproba sintetica pentru test")
    assert amprente.amprenta_fisier(cale)["tip"] == "PDF"


def test_scanare_sortata_fara_subdirectoare(tmp_path):
    (tmp_path / "b.txt").write_bytes(b"abc")
    (tmp_path / "a.txt").write_bytes(b"")
    (tmp_path / "subfolder").mkdir()
    (tmp_path / "subfolder/ascuns.txt").write_bytes(b"abc")
    assert [f["nume"] for f in amprente.scaneaza(tmp_path)] == ["a.txt", "b.txt"]


def test_cai_inexistente(tmp_path):
    with pytest.raises(FileNotFoundError):
        amprente.amprenta_fisier(tmp_path / "lipsa.txt")
    with pytest.raises(FileNotFoundError):
        amprente.scaneaza(tmp_path / "lipsa")


def test_with_inchide_la_citire_si_la_eroare(tmp_path, monkeypatch):
    cale = tmp_path / "test.txt"
    cale.write_bytes(b"abc")
    deschidere = builtins.open
    deschise = []

    def urmareste(*args, **kwargs):
        fisier = deschidere(*args, **kwargs)
        deschise.append(fisier)
        return fisier

    monkeypatch.setattr(amprente, "open", urmareste, raising=False)
    amprente.amprenta_fisier(cale)
    assert deschise[-1].closed
    with pytest.raises(ZeroDivisionError):
        with deschidere(cale, "rb") as fisier:
            fisier.read()
            1 / 0
    assert fisier.closed


def test_generator_echivalent_si_lenes(tmp_path):
    cale = tmp_path / "a.txt"
    cale.write_bytes(b"abc")
    generator = amprente.amprente_lenes(tmp_path)
    cale.write_bytes(b"")
    assert next(generator)["sha256"] == "e3b0c44298fc1c14"
    with pytest.raises(StopIteration):
        next(generator)
    assert list(amprente.amprente_lenes(tmp_path)) == amprente.scaneaza(tmp_path)


def test_folder_gol(tmp_path):
    assert amprente.scaneaza(tmp_path) == []
    assert list(amprente.amprente_lenes(tmp_path)) == []


def test_cli_si_import(tmp_path):
    (tmp_path / "a.txt").write_bytes(b"abc")
    proces = subprocess.run([sys.executable, "-X", "utf8", "-m", "arsenal.forensics.amprente", str(tmp_path)],
                           cwd=RADACINA, capture_output=True, text=True, encoding="utf-8")
    assert proces.returncode == 0 and proces.stderr == ""
    assert proces.stdout.split() == ["a.txt", "necunoscut", "ba7816bf8f01cfea"]
    proces = subprocess.run([sys.executable, "-X", "utf8", "-m", "arsenal.forensics.amprente", str(tmp_path / "lipsa")],
                           cwd=RADACINA, capture_output=True, text=True, encoding="utf-8")
    assert proces.returncode == 2 and "Eroare la citirea probelor" in proces.stderr
    proces = subprocess.run([sys.executable, "-X", "utf8", "-c", "import arsenal.forensics.amprente"],
                           cwd=RADACINA, capture_output=True, text=True, encoding="utf-8")
    assert proces.returncode == 0 and proces.stdout == proces.stderr == ""

