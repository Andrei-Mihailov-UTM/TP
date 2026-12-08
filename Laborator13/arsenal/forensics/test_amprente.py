import os
from arsenal.forensics.amprente import tip, amprenta_fisier, scaneaza

PROBE = os.path.join(os.path.dirname(__file__), "probe")


def test_tip_din_magic():
    assert tip(b"\x89PNG") == "PNG"
    assert tip(b"%PDF-1.4") == "PDF"
    assert tip(b"PK\x03\x04") == "ZIP"
    assert tip(b"text") == "necunoscut"


def test_amprenta_png():
    rezultat = amprenta_fisier(os.path.join(PROBE, "imagine.png"))
    assert rezultat == {"nume": "imagine.png", "tip": "PNG",
                        "sha256": "ea3a9848da7e6c1d"}


def test_scaneaza_toate():
    rezultat = scaneaza(PROBE)
    assert len(rezultat) == 4
    assert [f["nume"] for f in rezultat] == ["arhiva.zip", "imagine.png", "note.txt", "raport.pdf"]
    assert {f["tip"] for f in rezultat} == {"PNG", "PDF", "ZIP", "necunoscut"}
