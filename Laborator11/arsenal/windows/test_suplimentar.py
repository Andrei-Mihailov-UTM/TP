import json
from dataclasses import asdict
from pathlib import Path
import subprocess
import sys
import pytest
from arsenal.windows.inventar import Proces, Eveniment, Inventar
from arsenal.windows.inventar import procese_din_json, evenimente_din_json

RADACINA = Path(__file__).resolve().parents[2]


def test_roaming_si_forma_caii():
    for cale in [r"C:\Users\ana\AppData\Roaming\x.exe", "C:/Users/ana/temp/x.exe"]:
        assert Proces(1, "x.exe", "ana", cale).e_suspect() is True
    assert Proces(1, "x.exe", "ana", r"C:\Temporary\x.exe").e_suspect() is False
    assert Proces(1, "x.exe", "ana", "").e_suspect() is False


def test_evenimente_id_sau_nivel():
    for id_eveniment in [4625, 1102, 7045]:
        assert Eveniment(id_eveniment, "info", "Security", "ana", "test").e_suspect() is True
    assert Eveniment(9999, "critical", "System", "ana", "test").e_suspect() is True
    assert Eveniment(4624, "info", "Security", "ana", "test").e_suspect() is False


def test_incarcare_obiecte_si_bom(tmp_path):
    p = Proces(1, "x.exe", "ana", r"C:\Temp\x.exe")
    e = Eveniment(4625, "warning", "Security", "ana", "Eșec")
    cale = tmp_path / "procese.json"
    cale.write_text(json.dumps([asdict(p)]), encoding="utf-8-sig")
    assert procese_din_json(cale) == [p]
    assert Inventar.din_json(cale) == Inventar([p])
    cale = tmp_path / "evenimente.json"
    cale.write_text(json.dumps([asdict(e)], ensure_ascii=False), encoding="utf-8")
    assert evenimente_din_json(cale) == [e]


def test_grupare_filtrare_si_lungime():
    p = Proces(1, "x.exe", "ana", r"C:\Temp\x.exe")
    q = Proces(2, "x.exe", "ana", r"C:\Windows\x.exe")
    r = Proces(3, "y.exe", "SYSTEM", r"C:\Windows\y.exe")
    inv = Inventar([p, q, r])
    assert len(inv) == 3
    assert inv.suspecte() == [p]
    assert inv.pe_user() == {"ana": ["x.exe", "x.exe"], "SYSTEM": ["y.exe"]}
    assert inv.procese == [p, q, r]


def test_inventare_independente_si_goale():
    a = Inventar([])
    b = Inventar([])
    a.procese.append(Proces(1, "x", "ana", r"C:\Temp\x"))
    assert len(b) == 0
    assert b.suspecte() == [] and b.pe_user() == {}
    assert b.scor([]) == 0


def test_scor_numara_evenimentele_o_singura_data():
    inv = Inventar([Proces(1, "x", "ana", r"C:\Temp\x")])
    evenimente = [Eveniment(1102, "critical", "Security", "ana", "sters")]
    assert inv.scor(evenimente) == 2
    assert inv.scor(evenimente * 2) == 3


def test_explicatii():
    for id_eveniment, fragment in [(4625, "Autentificare"), (1102, "sters"), (7045, "serviciu")]:
        assert fragment in Eveniment(id_eveniment, "info", "", "", "").explica()
    assert "critic" in Eveniment(9999, "critical", "", "", "").explica()
    assert "fara regula" in Eveniment(4624, "info", "", "", "").explica()


def test_fisier_lipsa_json_invalid_si_camp_lipsa(tmp_path):
    cale = tmp_path / "procese.json"
    with pytest.raises(FileNotFoundError):
        procese_din_json(cale)
    cale.write_text("{", encoding="utf-8")
    with pytest.raises(json.JSONDecodeError):
        procese_din_json(cale)
    cale.write_text('[{"pid": 1}]', encoding="utf-8")
    with pytest.raises(TypeError):
        procese_din_json(cale)


def test_cli_json(tmp_path):
    p = Proces(1, "x.exe", "ana", r"C:\Temp\x.exe")
    e = Eveniment(1102, "critical", "Security", "ana", "Jurnal șters")
    (tmp_path / "procese.json").write_text(json.dumps([asdict(p)]), encoding="utf-8")
    (tmp_path / "evenimente.json").write_text(json.dumps([asdict(e)]), encoding="utf-8")
    proces = subprocess.run([sys.executable, "-X", "utf8", "-m", "arsenal.windows.inventar",
                            str(tmp_path), "--json"], cwd=RADACINA,
                           capture_output=True, text=True, encoding="utf-8")
    assert proces.returncode == 0 and proces.stderr == ""
    assert json.loads(proces.stdout) == {"procese_suspecte": [asdict(p)],
                                         "evenimente_alarma": [asdict(e)]}


def test_cli_eroare_si_import(tmp_path):
    proces = subprocess.run([sys.executable, "-m", "arsenal.windows.inventar", str(tmp_path)],
                           cwd=RADACINA, capture_output=True, text=True)
    assert proces.returncode == 2 and proces.stdout == ""
    assert "Eroare la citirea capturilor" in proces.stderr
    assert "Traceback" not in proces.stderr
    proces = subprocess.run([sys.executable, "-c", "import arsenal.windows.inventar"],
                           cwd=RADACINA, capture_output=True, text=True)
    assert proces.returncode == 0 and proces.stdout == proces.stderr == ""
