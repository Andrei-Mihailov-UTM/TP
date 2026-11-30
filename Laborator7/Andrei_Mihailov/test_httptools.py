import contextlib
from datetime import timedelta
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch, MagicMock
import requests
import httptools as unelte
import main as program


def raspuns(cod=200, continut=None):
    rezultat = requests.Response()
    rezultat.status_code = cod
    rezultat.url = unelte.BASE + '/get'
    rezultat.headers['Content-Type'] = 'application/json'
    rezultat.elapsed = timedelta(seconds=1.25)
    rezultat._content = json.dumps(continut or {}).encode()
    return rezultat


class TestHTTP(unittest.TestCase):
    def test_parametri_speciali(self):
        parametri = {'q': 'hello world & co'}
        with patch.object(unelte.requests, 'get', return_value=raspuns(continut={'args': parametri})) as cerere:
            self.assertEqual(unelte.search(parametri), parametri)
            self.assertEqual(cerere.call_args.kwargs['params'], parametri)

    def test_agent(self):
        with patch.object(unelte.requests, 'get', return_value=raspuns(continut={'headers': {'User-Agent': 'Test'}})) as cerere:
            self.assertEqual(unelte.fetch_with_agent('Test'), 'Test')
            self.assertEqual(cerere.call_args.kwargs['headers'], {'User-Agent': 'Test'})
            self.assertEqual(unelte.default_agent(), 'Test')
            self.assertNotIn('headers', cerere.call_args.kwargs)

    def test_post_json_si_formular(self):
        date = {'varsta': 19, 'oras': 'Bălți'}
        with patch.object(unelte.requests, 'post', return_value=raspuns(continut={'json': date, 'form': date})) as cerere:
            self.assertEqual(unelte.post_json(date), date)
            self.assertEqual(cerere.call_args.kwargs['json'], date)
            self.assertEqual(unelte.post_form(date), date)
            self.assertEqual(cerere.call_args.kwargs['data'], date)
            self.assertNotIn('json', cerere.call_args.kwargs)

    def test_stari_reale_nu_argumentul(self):
        for cod, asteptat in [(200, 'succes'), (404, 'eroare client'), (503, 'eroare server')]:
            with patch.object(unelte.requests, 'get', return_value=raspuns(cod)):
                self.assertEqual(unelte.describe_status(200), asteptat)
                self.assertEqual(unelte.is_ok(cod), cod < 400)

    def test_redirectari(self):
        rezultat = raspuns()
        rezultat.history = [raspuns(302), raspuns(302)]
        rezultat.headers['Location'] = '/relative-redirect/2'
        with patch.object(unelte.requests, 'get', return_value=rezultat) as cerere:
            self.assertEqual(unelte.count_redirects(2), 2)
            self.assertEqual(unelte.final_url(2), unelte.BASE+'/get')
            self.assertEqual(unelte.first_hop(3), '/relative-redirect/2')
            self.assertIs(cerere.call_args.kwargs['allow_redirects'], False)

    def test_aceeasi_sesiune(self):
        with patch.object(unelte.requests, 'Session') as fabrica:
            sesiune = fabrica.return_value.__enter__.return_value
            sesiune.get.side_effect = [raspuns(), raspuns(continut={'cookies': {'theme': 'dark'}})]
            self.assertEqual(unelte.cookie_demo('theme', 'dark'), {'theme': 'dark'})
            fabrica.assert_called_once()
            self.assertEqual(sesiune.get.call_count, 2)

    def test_fara_sesiune(self):
        with patch.object(unelte.requests, 'get', side_effect=[raspuns(), raspuns(continut={'cookies': {}})]) as cerere:
            self.assertEqual(unelte.no_session_demo('theme', 'dark'), {})
            self.assertEqual(cerere.call_count, 2)
            self.assertNotIn('cookies', cerere.call_args.kwargs)

    def test_raport_si_timeout(self):
        rezultat = raspuns(404)
        with patch.object(unelte.requests, 'get', return_value=rezultat) as cerere:
            fisa = unelte.report('/status/404')
            self.assertEqual(fisa['status'], 404)
            self.assertEqual(fisa['seconds'], 1.25)
            self.assertEqual(fisa['redirects'], 0)
            self.assertEqual(fisa['content_type'], 'application/json')
            self.assertEqual(cerere.call_args.kwargs['timeout'], 3)
        with patch.object(unelte.requests, 'get', side_effect=requests.Timeout):
            self.assertEqual(unelte.report('/delay/5'), {'status': None, 'error': 'timeout: 3 secunde'})

    def test_fara_conexiune(self):
        with patch.object(unelte.requests, 'get', side_effect=requests.ConnectionError), contextlib.redirect_stderr(io.StringIO()):
            self.assertIsNone(unelte.report('/get')['status'])
            self.assertIsNone(unelte.search({}))
            self.assertFalse(unelte.is_ok(200))

    def test_json_invalid(self):
        rezultat = raspuns()
        rezultat._content = b'<html>Eroare</html>'
        with patch.object(unelte.requests, 'get', return_value=rezultat), contextlib.redirect_stderr(io.StringIO()):
            self.assertIsNone(unelte.search({}))

    def test_login(self):
        for cod, asteptat in [(200, True), (401, False)]:
            with patch.object(unelte.requests, 'get', return_value=raspuns(cod)) as cerere:
                self.assertIs(unelte.check_login('admin', 'secret'), asteptat)
                self.assertEqual(cerere.call_args.kwargs['auth'], ('admin', 'secret'))

    def test_main_filtrare_sortare_numarare(self):
        fise = [{'status':200,'seconds':0.2}, {'status':404,'seconds':0.1}, {'status':None,'error':'timeout'}, {'status':200,'seconds':2.0}]
        afisare = io.StringIO()
        with tempfile.TemporaryDirectory() as temporar:
            with patch.object(program, 'PATHS', ['/rapid','/lipsa','/lent','/succes']), patch.object(program, 'report', side_effect=fise), patch.object(program, '__file__', str(Path(temporar)/'main.py')), contextlib.redirect_stdout(afisare):
                program.main()
            self.assertTrue((Path(temporar)/'report.json').exists())
        linii = afisare.getvalue().splitlines()
        self.assertTrue(linii[0].startswith('/succes'))
        self.assertTrue(linii[1].startswith('/rapid'))
        self.assertEqual(linii[2], 'Reusite: 2 | Esuate: 2')


if __name__ == '__main__':
    unittest.main()
