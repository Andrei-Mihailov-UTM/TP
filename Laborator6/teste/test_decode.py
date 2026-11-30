import base64
import hashlib
import unittest
from arsenal.forensics.decode import desfa, desfa_straturi, ghici_strat, sparge_xor, cauta_parola


class TestDecode(unittest.TestCase):
    def test_base64(self):
        strat, date = desfa('U2FsdXQ=')
        self.assertEqual((strat, date), ('base64', b'Salut'))

    def test_hex_si_url(self):
        self.assertEqual(desfa('48656c6c6f'), ('hex', b'Hello'))
        self.assertEqual(desfa('%2Fetc'), ('url', b'/etc'))
        self.assertEqual(desfa('%FF')[1], b'\xff')

    def test_ordinea_recunoasterii(self):
        self.assertEqual(ghici_strat('4142'), 'hex')
        self.assertEqual(ghici_strat('Salut!'), 'necunoscut')
        self.assertEqual(ghici_strat(''), 'necunoscut')
        self.assertEqual(ghici_strat('%ZZ'), 'necunoscut')

    def test_straturi_intermediare_citibile(self):
        clar = b'FLAG{test}'
        date = base64.b64encode(base64.b64encode(clar.hex().encode()))
        rezultat, pasi, motiv = desfa_straturi(date)
        self.assertEqual(rezultat, clar)
        self.assertEqual([pas['strat'] for pas in pasi], ['base64', 'base64', 'hex'])

    def test_limita(self):
        date = base64.b64encode(base64.b64encode(b'FLAG{x}'))
        rezultat, pasi, motiv = desfa_straturi(date, limita=1)
        self.assertEqual(motiv, 'limita de straturi')
        self.assertEqual(len(pasi), 1)

    def test_xor_pastreaza_candidatii(self):
        variante = sparge_xor(bytes(octet ^ 128 for octet in b'Salut!'))
        self.assertIn({'cheie': 128, 'rezultat': 'Salut!'}, variante)
        self.assertGreater(len(variante), 1)

    def test_dictionar_trei_algoritmi(self):
        for algoritm in ['md5', 'sha1', 'sha256']:
            tinta = hashlib.new(algoritm, b'dragon').hexdigest()
            self.assertEqual(cauta_parola(tinta, ['nimic', 'dragon']), (algoritm, 'dragon'))
            self.assertEqual(cauta_parola(tinta, ['nimic']), (algoritm, None))

    def test_hash_invalid(self):
        with self.assertRaises(ValueError):
            cauta_parola('nu este hash', ['parola'])


if __name__ == '__main__':
    unittest.main()
