# Laborator: funcții, metode și importuri pe web
# Student: Andrei Mihailov
"""Exercițiile 35–43: biblioteca standard."""
import json
from pathlib import Path
from urllib.parse import urlparse, urljoin
from webtools import (fetch, extract_links, split_links, ImageFinder,
                      page_fingerprint, resolve, cert_days_left)

BASE_URL = "https://cybercor.org"
ECHO_URL = "https://httpbin.org"
TIMEOUT = 10
TEST_HTML = '''<html><body>
<img src="/logo.png" alt="Logo"><IMG SRC="poza.jpg">
<img alt="imagine fără src"><img src="https://cdn.example.com/banner.webp" />
<a href="/despre">Aceasta nu este o imagine</a></body></html>'''


def parse_url():
    """Ex. 35: afișează componentele unui URL, fără a-l accesa."""
    parsed = urlparse(BASE_URL + "/path?x=1#top")
    print("Ex. 35 |", parsed.scheme, parsed.netloc, parsed.path, parsed.query, parsed.fragment)


def join_urls():
    """Ex. 36: construiește adrese complete, fără cereri suplimentare."""
    print("Ex. 36 |", [urljoin(BASE_URL, x) for x in ["/about", "contact.html", "../index.html"]])


def check_images(html: str):
    """Ex. 39: testează parserul înaintea utilizării pe HTML real."""
    finder = ImageFinder()
    finder.feed(TEST_HTML)
    print("Ex. 39 | fragment cunoscut:", finder.images)
    assert finder.images == ["/logo.png", "poza.jpg", "https://cdn.example.com/banner.webp"]
    print("Testul a trecut!")
    finder = ImageFinder()
    finder.feed(html)
    print("Pagina reală:", len(finder.images), "imagini; count(<img):", html.lower().count("<img"))
    for src in finder.images:
        print(src)
    # feed din HTMLParser apelează handle_starttag; noi nu o chemăm direct.


def save_headers(headers):
    """Ex. 41: salvează antetele și le citește înapoi din JSON."""
    with open("headers.json", "w", encoding="utf-8") as file:
        json.dump(dict(headers), file, indent=2, ensure_ascii=False)
    with open("headers.json", encoding="utf-8") as file:
        restored = json.load(file)
    print("Ex. 41 |", next((v for k, v in restored.items() if k.lower() == "content-type"), "lipsește"))


def main():
    """Execută demonstrațiile modulelor standard și păstrează HTML-ul verificat."""
    parse_url()
    join_urls()
    response = fetch(BASE_URL)
    links = extract_links(response.text)
    print("Ex. 37 | legături unice:", len(links))
    print(links)
    internal, external = split_links(links, BASE_URL)
    print("Ex. 38 | interne:", len(internal), "externe:", len(external))
    check_images(response.text)
    Path("rezultate").mkdir(exist_ok=True)
    Path("rezultate/pagina_sursa.html").write_text(response.text, encoding="utf-8")
    first, second = page_fingerprint(BASE_URL), page_fingerprint(BASE_URL)
    print("Ex. 40 | SHA-256 prima:", first)
    print("SHA-256 a doua:", second, "egale:", first == second)
    # Diferă dacă se schimbă orice octet, inclusiv conținut generat dinamic.
    save_headers(response.headers)
    print("Ex. 42 | IPv4:", resolve("cybercor.org"))
    print("Ex. 43 | zile certificat:", cert_days_left("cybercor.org"))


if __name__ == "__main__":
    main()
