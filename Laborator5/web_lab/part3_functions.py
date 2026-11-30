# Laborator: funcții, metode și importuri pe web
# Student: Andrei Mihailov
"""Ex. 21–34. Funcțiile au fost mutate în webtools la exercițiul 44."""
import requests
from webtools import (fetch, get_status, get_title, page_exists, check_paths,
                      get_header, security_headers, score_headers, fetch_robots,
                      disallowed_paths, response_times, log)

BASE_URL = "https://cybercor.org"
ECHO_URL = "https://httpbin.org"
TIMEOUT = 10


def main():
    """Apelează cel puțin o dată fiecare funcție din partea a treia."""
    response = fetch(BASE_URL)
    print("Ex. 21 | fetch:", response.status_code)
    for path in ["/", "/robots.txt", "/sitemap.xml"]:
        print("Ex. 22 |", path, get_status(BASE_URL + path))
    print("Ex. 23 | implicit:", fetch(BASE_URL).status_code)
    try:
        print("timeout=3:", fetch(BASE_URL, timeout=3).status_code)
    except requests.Timeout:
        print("timeout=3: serverul nu a răspuns în intervalul permis")
    print("Ex. 24 |", get_title(response.text))
    print("Ex. 25")
    help(get_title)
    try:
        get_status(123)
    except requests.RequestException as error:
        print("Ex. 26 |", type(error).__name__, str(error))
    # Type hints nu verifică tipurile în timpul execuției. requests respinge URL-ul.
    print("Ex. 27 | domeniu inexistent:", page_exists("https://this-domain-does-not-exist.invalid"))
    print("Ex. 28 |", check_paths(BASE_URL, ["/", "/robots.txt", "/sitemap.xml"]))
    print("Ex. 29 | Server:", get_header(BASE_URL, name="Server"))
    results = security_headers(BASE_URL)
    print("Ex. 30 |", results)
    print("Ex. 31 |", score_headers(security_headers(BASE_URL)))
    print("Ex. 32 |", disallowed_paths(fetch_robots(BASE_URL)))
    print("Ex. 32 | None:", disallowed_paths(None))
    print("Ex. 33 |", response_times(BASE_URL, BASE_URL + "/robots.txt"))
    print("Ex. 34")
    log("verificat", url=BASE_URL, status=response.status_code)
    # print afișează; return livrează o valoare reutilizabilă de apelant.


if __name__ == "__main__":
    main()
