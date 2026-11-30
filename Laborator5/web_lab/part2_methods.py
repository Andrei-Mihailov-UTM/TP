# Laborator: funcții, metode și importuri pe web
# Student: Andrei Mihailov
"""Exercițiile 9–20: metode și atribute."""
import requests
from webtools import fetch, get_title, pause, redirect_pause

BASE_URL = "https://cybercor.org"
ECHO_URL = "https://httpbin.org"
TIMEOUT = 10


def main():
    """Analizează răspunsuri reale și verifică antetul la httpbin."""
    response = fetch(BASE_URL)
    print("Ex. 9 | status:", response.status_code)  # atribut
    print("ok:", response.ok)  # atribut
    print("url:", response.url)  # atribut
    print("encoding:", response.encoding)  # atribut
    print("Ex. 10")
    response.raise_for_status()  # metodă
    try:
        missing = fetch(BASE_URL + "/this-page-does-not-exist")
        missing.raise_for_status()
        print("Serverul a răspuns fără eroare HTTP:", missing.status_code)
    except requests.HTTPError as error:
        print("Pagina cerută nu este disponibilă; cod:", error.response.status_code)
    print("Ex. 11 | antete")
    for name, value in response.headers.items():
        print(f"{name}: {value}")
    print("Ex. 12 | Server:", response.headers.get("Server", "lipsește"))
    print("Content-Type:", response.headers.get("Content-Type", "lipsește"))
    print("content-type:", response.headers.get("content-type", "lipsește"))
    # CaseInsensitiveDict ignoră diferențele dintre majuscule și minuscule.
    print("Ex. 13 | cyber:", response.text.lower().count("cyber"))
    # lower întoarce tot un str, deci rezultatul are metoda count.
    print("Ex. 14 | titlu:", get_title(response.text))
    lines = response.text.splitlines()
    print("Ex. 15 | linii:", len(lines), "lungimea maximă:", len(max(lines, key=len, default="")))
    print("Ex. 16 |", "Conexiune securizată" if response.url.startswith("https://") else "Conexiune nesecurizată")
    redirected = fetch("http://cybercor.org")
    print("Ex. 17 | redirecționări:", len(redirected.history))
    for step in redirected.history:
        print(step.status_code, step.url, "->", step.headers.get("Location"))
    print("Final:", redirected.status_code, redirected.url)
    pause()
    head = requests.head(BASE_URL, timeout=TIMEOUT, allow_redirects=True, hooks={"response": redirect_pause})
    get_response = fetch(BASE_URL)
    print("Ex. 18 | HEAD:", len(head.content), "GET:", len(get_response.content), "octeți")
    # HEAD nu are corp; GET descarcă și corpul, chiar dacă antetele sunt similare.
    print("Ex. 19")
    if not response.cookies:
        print("Niciun cookie setat")
    for cookie in response.cookies:
        print(cookie.name, cookie.secure)
    print("Ex. 20")
    agent = "WebLab-Andrei-Mihailov"
    with requests.Session() as session:
        session.headers.update({"User-Agent": agent})
        pause()
        echo = session.get(ECHO_URL + "/headers", timeout=TIMEOUT)
        echo.raise_for_status()
        received = echo.json()["headers"].get("User-Agent")
        print("User-Agent trimis:", echo.request.headers["User-Agent"])
        print("User-Agent primit:", received)
        print("Confirmat:", received == agent)
    # text este proprietate; json() este metodă care interpretează corpul ca JSON.


if __name__ == "__main__":
    main()
