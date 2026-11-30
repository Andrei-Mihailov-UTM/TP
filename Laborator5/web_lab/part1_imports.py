# Laborator: funcții, metode și importuri pe web
# Student: Andrei Mihailov
"""Exercițiile 1–8: importuri și prima comunicare HTTP."""
import time
import urllib.request
import urllib.error
import requests
import requests as rq
from requests import get
from webtools import pause, redirect_pause

BASE_URL = "https://cybercor.org"
ECHO_URL = "https://httpbin.org"
TIMEOUT = 10


def main():
    """Execută demonstrațiile importurilor."""
    print("Ex. 1 | requests:", requests.__version__)
    # requests este extern și se instalează cu pip; urllib este inclus în Python.
    for label, call in [("2 requests.get", requests.get), ("2 get", get), ("3 rq.get", rq.get)]:
        pause()
        r = call(BASE_URL, timeout=TIMEOUT, hooks={"response": redirect_pause})
        print("Ex.", label, "| status:", r.status_code)
    # requests.get indică proveniența; importul direct scurtează apelul.
    # Un alias consacrat scurtează numele; unul neclar îngreunează citirea.
    pause()
    try:
        with urllib.request.urlopen(BASE_URL, timeout=TIMEOUT) as response:
            print("Ex. 4 | status:", response.status)
            print(response.read().decode("utf-8")[:200])
    except urllib.error.HTTPError as error:
        # urllib ridică HTTPError pentru 4xx/5xx; obiectul permite citirea corpului.
        print("Ex. 4 | status:", error.code, "| răspuns HTTP respins de server")
        print(error.read().decode("utf-8", errors="replace")[:200])
    print("Ex. 5 | dir(requests):", dir(requests))
    # get este funcție, Session este clasă, exceptions este modul.
    print("Ex. 6 | help(requests.get)")
    help(requests.get)
    pause()
    print("timeout:", requests.get(BASE_URL, timeout=TIMEOUT).status_code)
    pause()
    start = time.perf_counter()
    response = requests.get(BASE_URL, timeout=TIMEOUT, hooks={"response": redirect_pause})
    elapsed = time.perf_counter() - start
    print(f"Ex. 7 | perf_counter={elapsed:.6f}s; response.elapsed={response.elapsed.total_seconds():.6f}s")
    # perf_counter include și citirea corpului. elapsed măsoară până la antete.
    try:
        import bs4
        print("Ex. 8 | bs4 disponibil:", bs4.__version__)
    except ImportError:
        print("Instalați modulul cu: pip install beautifulsoup4")
    # Modul: unitate importabilă. Pachet: grupează module. Bibliotecă: ansamblu
    # de funcționalități reutilizabile, posibil cu mai multe pachete.


if __name__ == "__main__":
    main()
