import tempfile
from pathlib import Path
import unittest
from PIL import Image
from arsenal.forensics.forensics import tip_real, grade_zecimale, citeste_metadate, extrage_arhiva
from arsenal.forensics.stego import ascunde, dezvaluie


class TestFisiere(unittest.TestCase):
    def setUp(self):
        self.temporar = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporar.cleanup)
        self.folder = Path(self.temporar.name)
        self.poza = self.folder / 'gazda.png'
        Image.new('RGB', (20, 20), (70, 110, 160)).save(self.poza)

    def test_semnatura_ignora_extensia(self):
        cale = self.folder / 'fals.jpg'
        cale.write_bytes(b'%PDF-1.7')
        self.assertEqual(tip_real(cale), 'pdf')
        self.assertEqual(tip_real(self.poza), 'png')

    def test_gps_sud_vest(self):
        self.assertAlmostEqual(grade_zecimale((28, 51, 27), 'W'), -28.8575)
        self.assertAlmostEqual(grade_zecimale((47, 1, 0), 'S'), -47.0166666667)

    def test_fara_exif(self):
        self.assertIsNone(citeste_metadate(self.poza)['gps'])

    def test_fara_zip(self):
        with self.assertRaises(ValueError):
            extrage_arhiva(self.poza, self.folder / 'extras')

    def test_lsb_utf8_si_diferenta_maxima(self):
        destinatie = self.folder / 'stego.png'
        ascunde(self.poza, 'Salut, țară!', destinatie)
        self.assertEqual(dezvaluie(destinatie), 'Salut, țară!')
        with Image.open(self.poza) as prima, Image.open(destinatie) as a_doua:
            self.assertLessEqual(max(abs(a-b) for a,b in zip(prima.tobytes(), a_doua.tobytes())), 1)

    def test_lsb_limite(self):
        destinatie = self.folder / 'stego.png'
        with self.assertRaises(ValueError):
            ascunde(self.poza, 'a' * 151, destinatie)
        with self.assertRaises(ValueError):
            ascunde(self.poza, 'a\0b', destinatie)
        with self.assertRaises(ValueError):
            ascunde(self.poza, 'salut', self.folder / 'gresit.jpg')

    def test_terminator_lipsa(self):
        Image.new('RGB', (4, 4), (255, 255, 255)).save(self.poza)
        with self.assertRaises(ValueError):
            dezvaluie(self.poza)


if __name__ == '__main__':
    unittest.main()
