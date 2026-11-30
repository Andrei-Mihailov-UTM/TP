# Laborator: funcții, metode și importuri pe web
# Student: Andrei Mihailov
"""Exercițiile 44–50: modul propriu, CLI și rapoarte."""
import argparse
import csv
from datetime import datetime
import webtools
from webtools import get_title, security_headers, DEFAULT_HEADERS

BASE_URL = "https://cybercor.org"
ECHO_URL = "https://httpbin.org"
TIMEOUT = 10


def main():
    """Primește URL-ul permis și creează report.csv și report.json."""
    parser = argparse.ArgumentParser(description="Raportul site-ului pentru laboratorul 5")
    parser.add_argument("url", choices=[BASE_URL, BASE_URL + "/"], help="https://cybercor.org")
    args = parser.parse_args()
    print("Ex. 44 |", webtools.get_title(webtools.fetch(args.url).text))
    response = webtools.fetch(args.url)
    print("Ex. 45 | import direct:", get_title(response.text))
    print("Antete:", security_headers(args.url))
    # O definiție locală get_title ulterioară importului ar înlocui numele importat.
    # Cu webtools.get_title, proveniența rămâne explicită.
    print("Ex. 46 | import webtools: autotestul nu rulează")
    # La rulare directă __name__ este '__main__'; la import este 'webtools'.
    print("Ex. 47 | DEFAULT_HEADERS:", DEFAULT_HEADERS)
    print("Ex. 48 | URL primit:", args.url)
    results = webtools.check_paths(args.url, ["/", "/robots.txt", "/sitemap.xml"])
    with open("report.csv", "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=["path", "status", "checked_at"])
        writer.writeheader()
        for path, status in results.items():
            writer.writerow({"path": path, "status": status,
                             "checked_at": datetime.now().astimezone().isoformat()})
    print("Ex. 49 | report.csv:", results)
    print("Ex. 50")
    webtools.site_report(args.url)


if __name__ == "__main__":
    main()
