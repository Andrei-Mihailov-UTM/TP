# Laborator: funcții, metode și importuri pe web
# Student: Andrei Mihailov
"""Bonus: HTML cu BeautifulSoup, comparat cu soluția simplă."""
from bs4 import BeautifulSoup
from webtools import fetch, get_title, extract_links

BASE_URL = "https://cybercor.org"
ECHO_URL = "https://httpbin.org"
TIMEOUT = 10


def get_title_bs4(html: str) -> str:
    """Citește titlul chiar dacă tagul are atribute sau majuscule."""
    title = BeautifulSoup(html, "html.parser").title
    return title.get_text(strip=True) if title else ""


def extract_links_bs4(html: str) -> list[str]:
    """Citește href indiferent de tipul ghilimelelor și elimină duplicatele."""
    return list(dict.fromkeys(tag["href"] for tag in BeautifulSoup(html, "html.parser").find_all(href=True)))


def main():
    """Compară metodele pe un fragment cunoscut și pe pagina reală."""
    html = "<TITLE class='x'>Salut &amp; Python</TITLE><a href='/a'>A</a>"
    print("Fragment cunoscut: simplu=", repr(get_title(html)), "bs4=", repr(get_title_bs4(html)))
    assert get_title_bs4(html) == "Salut & Python"
    assert extract_links_bs4(html) == ["/a"]
    real = fetch(BASE_URL).text
    print("Titlu simplu:", get_title(real))
    print("Titlu bs4:", get_title_bs4(real))
    print("Legături regex:", len(extract_links(real)), "bs4:", len(extract_links_bs4(real)))
    # Parserul tratează ghilimele simple, majuscule și entități HTML.
    # Nu este un mecanism de validare a securității paginii.


if __name__ == "__main__":
    main()
