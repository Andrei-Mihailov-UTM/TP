"""Trusa HTTP: parametri, anteturi, POST, stari, redirectari si cookie-uri."""
import sys
import requests

BASE = 'https://httpbin.org'
PATHS = ['/get', '/redirect/2', '/delay/1', '/status/404', '/delay/5']


def _cerere(metoda, cale, **optiuni):
    """Erorile de transport sunt afisate, fara oprirea demonstratiei."""
    try:
        return getattr(requests, metoda)(BASE + cale, timeout=10, **optiuni)
    except requests.RequestException as eroare:
        print(f'Cererea {cale} a esuat: {eroare}', file=sys.stderr)
        return None


def _camp_json(raspuns, camp):
    if raspuns is None:
        return None
    try:
        raspuns.raise_for_status()
        return raspuns.json()[camp]
    except (requests.RequestException, ValueError, KeyError, TypeError) as eroare:
        print(f'Raspuns neasteptat: {eroare}', file=sys.stderr)
        return None


def search(params):
    """Returneaza parametrii confirmati de server, sau None la eroare."""
    return _camp_json(_cerere('get', '/get', params=params), 'args')


def search_url(params):
    """Returneaza URL-ul construit de requests cu params."""
    raspuns = _cerere('get', '/get', params=params)
    return raspuns.url if raspuns is not None else None


def fetch_with_agent(agent):
    anteturi = _camp_json(_cerere('get', '/headers', headers={'User-Agent': agent}), 'headers')
    return anteturi.get('User-Agent') if isinstance(anteturi, dict) else None


def default_agent():
    anteturi = _camp_json(_cerere('get', '/headers'), 'headers')
    return anteturi.get('User-Agent') if isinstance(anteturi, dict) else None


def post_json(data):
    return _camp_json(_cerere('post', '/post', json=data), 'json')


def post_form(data):
    return _camp_json(_cerere('post', '/post', data=data), 'form')


def describe_status(code):
    raspuns = _cerere('get', f'/status/{code}')
    if raspuns is None:
        return 'eroare de conexiune'
    cod = raspuns.status_code
    if 200 <= cod < 300:
        return 'succes'
    if 400 <= cod < 500:
        return 'eroare client'
    if 500 <= cod < 600:
        return 'eroare server'
    return 'alt cod de stare'


def is_ok(code):
    raspuns = _cerere('get', f'/status/{code}')
    if raspuns is None:
        return False
    try:
        raspuns.raise_for_status()
        return True
    except requests.HTTPError:
        return False


def count_redirects(n):
    raspuns = _cerere('get', f'/redirect/{n}')
    return len(raspuns.history) if raspuns is not None else None


def final_url(n):
    raspuns = _cerere('get', f'/redirect/{n}')
    return raspuns.url if raspuns is not None else None


def first_hop(n):
    raspuns = _cerere('get', f'/redirect/{n}', allow_redirects=False)
    return raspuns.headers.get('Location') if raspuns is not None else None


def cookie_demo(name, value):
    try:
        with requests.Session() as sesiune:
            raspuns = sesiune.get(BASE + '/cookies/set', params={name: value}, timeout=10)
            raspuns.raise_for_status()
            return _camp_json(sesiune.get(BASE + '/cookies', timeout=10), 'cookies')
    except requests.RequestException as eroare:
        print(f'Sesiunea a esuat: {eroare}', file=sys.stderr)
        return None


def no_session_demo(name, value):
    raspuns = _cerere('get', '/cookies/set', params={name: value})
    if raspuns is None:
        return None
    try:
        raspuns.raise_for_status()
    except requests.HTTPError as eroare:
        print(f'Setarea cookie-ului a esuat: {eroare}', file=sys.stderr)
        return None
    # Al doilea apel nu primeste cookie-urile primului apel.
    return _camp_json(_cerere('get', '/cookies'), 'cookies')


def report(path):
    try:
        raspuns = requests.get(BASE + path, timeout=3)
        return {'status': raspuns.status_code, 'final_url': raspuns.url,
                'redirects': len(raspuns.history),
                'seconds': raspuns.elapsed.total_seconds(),
                'content_type': raspuns.headers.get('Content-Type', '')}
    except requests.Timeout:
        return {'status': None, 'error': 'timeout: 3 secunde'}
    except requests.RequestException as eroare:
        return {'status': None, 'error': type(eroare).__name__}


def check_login(user, password):
    raspuns = _cerere('get', '/basic-auth/admin/secret', auth=(user, password))
    return raspuns is not None and raspuns.status_code == 200


def main():
    # Pastreaza si rularea directa a httptools.py dupa mutarea buclei.
    from main import main as ruleaza
    return ruleaza()


if __name__ == '__main__':
    main()
