import contextlib
import io
import unittest
from inventar import pe_servicii, peste_prag, port_valid


class TestInventar(unittest.TestCase):
    def test_conversie_port(self):
        self.assertEqual(port_valid('443'), 443)
        self.assertIsNone(port_valid('abc'))

    def test_serviciu_repetat(self):
        tinte = [{'gazda': 'a', 'port': '80', 'serviciu': 'http'},
                 {'gazda': 'b', 'port': '8080', 'serviciu': 'http'}]
        self.assertEqual(pe_servicii(tinte), {'http': [80, 8080]})

    def test_serviciu_lipsa(self):
        self.assertEqual(pe_servicii([{'gazda': 'a', 'port': '5432'}]),
                         {'necunoscut': [5432]})

    def test_liste_goale(self):
        self.assertEqual(pe_servicii([]), {})
        self.assertEqual(peste_prag([], 1000), [])

    def test_port_invalid(self):
        tinte = [{'gazda': 'a', 'port': 'abc'}]
        with contextlib.redirect_stdout(io.StringIO()) as mesaj:
            self.assertEqual(pe_servicii(tinte), {})
        self.assertIn('port invalid abc', mesaj.getvalue())
        self.assertEqual(peste_prag(tinte, 1000), [])

    def test_prag_strict_si_parcurgere_completa(self):
        tinte = [{'gazda': 'a', 'port': '1000'},
                 {'gazda': 'b', 'port': '1001'},
                 {'gazda': 'c', 'port': '2000'}]
        self.assertEqual(peste_prag(tinte, 1000), ['b', 'c'])


if __name__ == '__main__':
    unittest.main()
