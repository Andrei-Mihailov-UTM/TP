from arsenal.windows.inventar import Proces


def test_proces_din_temp_e_suspect():
    p = Proces(1, "x.exe", "ana", r"C:\Users\ana\AppData\Local\Temp\x.exe")
    assert p.e_suspect() is True
    assert p == Proces(1, "x.exe", "ana", p.cale)


def test_proces_din_windows_nu_e_suspect():
    p = Proces(2, "svchost.exe", "SYSTEM", r"C:\Windows\System32\svchost.exe")
    assert p.e_suspect() is False
    assert p != Proces(3, "svchost.exe", "SYSTEM", p.cale)
