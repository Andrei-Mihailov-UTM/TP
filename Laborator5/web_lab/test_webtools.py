"""Teste locale: fragmente cunoscute și erori controlate, fără trafic web."""
import contextlib
import io
import unittest
from unittest.mock import patch
import requests
import webtools as w
from part4_modules import TEST_HTML
from bonus_bs4 import get_title_bs4, extract_links_bs4


class WebToolsTests(unittest.TestCase):
    """Verifică analiza datelor și tratarea situațiilor negative."""

    def test_title_and_missing_tags(self):
        """Titlul este curățat, iar tagurile lipsă nu produc felieri greșite."""
        self.assertEqual(w.get_title('<title> Salut </title>'), 'Salut')
        self.assertEqual(w.get_title('fără titlu'), '')
        self.assertEqual(w.get_title('<title>incomplet'), '')

    def test_robots_comments_none_empty(self):
        """None, comentariile și directivele vide sunt tratate explicit."""
        self.assertEqual(w.disallowed_paths(None), [])
        self.assertEqual(w.disallowed_paths('Disallow: /admin # notă\nDisallow:\nAllow: /\ndisallow: /b'), ['/admin', '/b'])

    def test_links_unique_and_schemes(self):
        """Linkurile repetate și schemele non-web nu umflă numărătoarea."""
        self.assertEqual(w.extract_links('<a href="/a"><a href="/a">'), ['/a'])
        a, b = w.split_links(['/a', 'https://cybercor.org/a', 'https://outside.example/x', 'mailto:a@example.com'], w.BASE_URL)
        self.assertEqual(a, ['https://cybercor.org/a'])
        self.assertEqual(b, ['https://outside.example/x'])

    def test_image_parser(self):
        """Verifică exact cele trei imagini din fragmentul profesorului."""
        finder = w.ImageFinder()
        finder.feed(TEST_HTML)
        self.assertEqual(finder.images, ['/logo.png', 'poza.jpg', 'https://cdn.example.com/banner.webp'])

    def test_bonus_parser(self):
        """BeautifulSoup acoperă majuscule, atribute și entități HTML."""
        self.assertEqual(get_title_bs4('<TITLE x="1">A &amp; B</TITLE>'), 'A & B')
        self.assertEqual(extract_links_bs4("<a href='/a'><a href='/a'>"), ['/a'])

    def test_header_score(self):
        """Scorul folosește valorile booleene și numărul real de antete."""
        self.assertEqual(w.score_headers(dict(zip(w.SECURITY_HEADERS, [True, False, True, True, False]))), '3/5')

    @patch('webtools.fetch', side_effect=requests.Timeout('test controlat'))
    def test_network_failure(self, mocked):
        """O eroare de transport produce False sau None, nu un HTTP inventat."""
        self.assertFalse(w.page_exists(w.BASE_URL))
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(w.check_paths(w.BASE_URL, ['/']), {'/': None})

    @patch('webtools.fetch')
    def test_missing_robots_and_http_error(self, mocked):
        """404 și 500 sunt diferențiate; raise_for_status este verificat local."""
        response = requests.Response()
        response.status_code = 404
        mocked.return_value = response
        self.assertIsNone(w.fetch_robots(w.BASE_URL))
        response.status_code = 500
        with self.assertRaises(requests.HTTPError):
            w.fetch_robots(w.BASE_URL)

    @patch('webtools.pause')
    @patch('webtools.requests.get')
    def test_timeout_and_custom_header_scope(self, get, pause):
        """Timeoutul ajunge în requests; User-Agent personalizat doar la httpbin."""
        w.fetch(w.BASE_URL, timeout=3)
        self.assertEqual(get.call_args.kwargs['timeout'], 3)
        self.assertIsNone(get.call_args.kwargs['headers'])
        w.fetch(w.ECHO_URL + '/headers')
        self.assertEqual(get.call_args.kwargs['headers'], w.DEFAULT_HEADERS)


if __name__ == '__main__':
    unittest.main(verbosity=2)
