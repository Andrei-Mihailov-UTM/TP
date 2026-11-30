from arsenal.privesc.diferenta import compara


def test_doar_ce_e_nou():
    # Un binar periculos deja prezent nu trebuie raportat ca nou.
    baza = {"/usr/bin/passwd", "/usr/bin/find"}
    acum = baza | {"/bin/cp", "/opt/unealta"}
    raport = compara(baza, acum)
    assert raport["noi"] == ["/bin/cp", "/opt/unealta"]
    assert raport["periculoase"] == ["/bin/cp"]
    assert raport["risc"] == {"cp": "mare", "unealta": "normal"}
