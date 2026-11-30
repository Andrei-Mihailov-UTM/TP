"""Apelurile din fisa, executate pe httpbin.org; rezultatele raman nemodificate."""
import json
from pathlib import Path
import httptools as unelte

apeluri = [
    ('search', [{'q': 'python', 'page': '2'}]),
    ('search', [{'q': 'hello world & co'}]),
    ('search_url', [{'q': 'hello world & co'}]),
    ('fetch_with_agent', ['MyBot/1.0']),
    ('default_agent', []),
    ('post_json', [{'name': 'Ana', 'age': 19, 'tags': ['a', 'b']}]),
    ('post_form', [{'user': 'ana', 'city': 'Bălți'}]),
    ('describe_status', [200]), ('describe_status', [404]), ('describe_status', [503]),
    ('is_ok', [204]), ('is_ok', [500]),
    ('count_redirects', [3]), ('final_url', [2]), ('first_hop', [3]),
    ('cookie_demo', ['theme', 'dark']), ('no_session_demo', ['theme', 'dark']),
    ('check_login', ['admin', 'secret']), ('check_login', ['admin', 'gresit']),
]


def main():
    rezultate = []
    for nume, argumente in apeluri:
        rezultat = getattr(unelte, nume)(*argumente)
        print(f'{nume}({argumente!r}) -> {rezultat!r}')
        rezultate.append({'functie': nume, 'argumente': argumente, 'rezultat': rezultat})
    destinatie = Path(__file__).with_name('rezultate')
    destinatie.mkdir(exist_ok=True)
    (destinatie / 'demonstratie.json').write_text(json.dumps(rezultate, ensure_ascii=False, indent=2), encoding='utf-8')


if __name__ == '__main__':
    main()
