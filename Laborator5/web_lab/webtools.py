# Laborator: funcții, metode și importuri pe web
# Student: Andrei Mihailov
"""Funcții reutilizabile pentru laboratorul 5; importul nu trimite cereri."""
import hashlib
import json
import re
import socket
import ssl
import time
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from typing import Optional
from urllib.parse import urljoin, urlparse

import requests

BASE_URL = "https://cybercor.org"
ECHO_URL = "https://httpbin.org"
TIMEOUT = 10
DEFAULT_HEADERS = {"User-Agent": "WebLab-Andrei-Mihailov"}
SECURITY_HEADERS = (
    "Strict-Transport-Security", "Content-Security-Policy",
    "X-Frame-Options", "X-Content-Type-Options", "Referrer-Policy",
)


def pause() -> None:
    """Păstrează o pauză de o secundă înaintea unei cereri noi."""
    time.sleep(1)


def redirect_pause(response, *args, **kwargs):
    """Aplică pauza și între cererile dintr-un lanț de redirecționări."""
    if response.is_redirect:
        time.sleep(1)
    return response


def fetch(url: str, timeout: float = TIMEOUT) -> requests.Response:
    """Descarcă o pagină prin GET, cu timeout și pauze între cereri."""
    pause()
    # Ex. 47 cere DEFAULT_HEADERS în fetch; regula generală rezervă
    # antetele personalizate pentru httpbin. Le aplicăm numai acolo.
    headers = DEFAULT_HEADERS if urlparse(str(url)).hostname == "httpbin.org" else None
    return requests.get(url, timeout=timeout, headers=headers,
                        hooks={"response": redirect_pause})


def get_status(url: str) -> int:
    """Returnează codul HTTP; adnotarea str nu validează argumentul."""
    return fetch(url).status_code


def get_title(html: str) -> str:
    """Extrage titlul prin find și slicing; întoarce șir gol dacă lipsește."""
    start = html.find("<title>")
    if start == -1:
        return ""
    start += len("<title>")
    end = html.find("</title>", start)
    return html[start:end].strip() if end != -1 else ""


def page_exists(url: str) -> bool:
    """Întoarce True pentru răspunsul final 200, False la erori de rețea."""
    try:
        return get_status(url) == 200
    except requests.RequestException:
        return False


def check_paths(base: str, paths: list[str]) -> dict[str, Optional[int]]:
    """Verifică numai căile primite; None înseamnă eroare de transport."""
    results = {}
    for path in paths:
        try:
            results[path] = get_status(urljoin(base, path))
        except requests.RequestException as error:
            results[path] = None
            log("Cerere eșuată", path=path, error=type(error).__name__)
    return results


def get_header(url: str, name: str, default: str = "lipsește") -> str:
    """Returnează antetul indicat sau valoarea implicită."""
    return fetch(url).headers.get(name, default)


def security_headers(url: str) -> dict[str, bool]:
    """Verifică prezența celor cinci antete, nu eficacitatea politicilor."""
    headers = fetch(url).headers
    return {name: name in headers for name in SECURITY_HEADERS}


def score_headers(results: dict[str, bool]) -> str:
    """Numără valorile True și întoarce scorul prezenței antetelor."""
    return f"{sum(results.values())}/{len(results)}"


def fetch_robots(base: str) -> Optional[str]:
    """Returnează robots.txt pentru HTTP 200, None dacă lipsește."""
    response = fetch(urljoin(base, "/robots.txt"))
    if response.status_code == 404:
        return None
    response.raise_for_status()
    return response.text if response.status_code == 200 else None


def disallowed_paths(robots_text: Optional[str]) -> list[str]:
    """Extrage toate directivele Disallow nevidе, fără comentarii."""
    paths = []
    for line in (robots_text or "").splitlines():
        line = line.split("#", 1)[0].strip()
        name, separator, value = line.partition(":")
        if separator and name.strip().lower() == "disallow" and value.strip():
            paths.append(value.strip())
    return paths


def response_times(*urls: str) -> dict[str, float]:
    """Măsoară durata GET complet, fără pauza de politețe de dinainte."""
    results = {}
    for url in urls:
        pause()
        started = time.perf_counter()
        requests.get(url, timeout=TIMEOUT, hooks={"response": redirect_pause})
        results[url] = time.perf_counter() - started
    return results


def log(message: str, **details) -> None:
    """Afișează un mesaj urmat de perechi nume=valoare."""
    print(" | ".join([message] + [f"{key}={value}" for key, value in details.items()]))


def extract_links(html: str) -> list[str]:
    """Extrage href între ghilimele duble, fără duplicate, în ordinea apariției."""
    return list(dict.fromkeys(re.findall(r'href="([^"]+)"', html)))


def split_links(links: list[str], domain: str) -> tuple[list[str], list[str]]:
    """Separă URL-urile HTTP(S) după netloc; ignoră mailto, tel și javascript."""
    base = domain if "://" in domain else "https://" + domain
    netloc = urlparse(base).netloc.lower()
    internal, external = [], []
    for link in links:
        full = urljoin(base, link)
        parsed = urlparse(full)
        if parsed.scheme not in ("http", "https"):
            continue
        target = internal if parsed.netloc.lower() == netloc else external
        if full not in target:
            target.append(full)
    return internal, external


class ImageFinder(HTMLParser):
    """Colectează atributele src ale imaginilor, în ordinea din HTML."""

    def __init__(self):
        """Inițializează parserul și lista imaginilor."""
        super().__init__()
        self.images = []

    def handle_starttag(self, tag, attrs):
        """Este apelată automat de feed la întâlnirea unui tag de început."""
        if tag == "img":
            src = dict(attrs).get("src")
            if src:
                self.images.append(src)


def page_fingerprint(url: str) -> str:
    """Calculează SHA-256 pe octeții corpului răspunsului."""
    return hashlib.sha256(fetch(url).content).hexdigest()


def resolve(hostname: str) -> str:
    """Rezolvă numele DNS la o adresă IPv4."""
    return socket.gethostbyname(hostname)


def cert_days_left(hostname: str) -> int:
    """Verifică certificatul TLS și întoarce numărul de zile întregi rămase."""
    pause()
    context = ssl.create_default_context()
    with socket.create_connection((hostname, 443), timeout=TIMEOUT) as sock:
        with context.wrap_socket(sock, server_hostname=hostname) as secure:
            expiration = secure.getpeercert()["notAfter"]
    remaining = ssl.cert_time_to_seconds(expiration) - datetime.now(timezone.utc).timestamp()
    return int(remaining // 86400)


def site_report(url: str) -> dict:
    """Colectează, afișează și salvează date reale; erorile rămân explicite."""
    response = fetch(url)
    host = urlparse(url).hostname
    internal, external = split_links(extract_links(response.text), response.url)
    result = {
        "url": url, "checked_at": datetime.now().astimezone().isoformat(),
        "status": response.status_code, "final_url": response.url,
        "title": get_title(response.text), "ip": None,
        "redirects": [], "http_final_url": None, "http_final_status": None,
        "security_headers": None, "security_score": None,
        "certificate_days_left": None,
        "links": {"internal": internal, "external": external},
        "link_counts": {"internal": len(internal), "external": len(external)},
        "disallowed_paths": None, "robots_available": None, "errors": {},
    }
    try:
        result["ip"] = resolve(host)
    except OSError as error:
        result["errors"]["dns"] = str(error)
    try:
        first = urlparse(url)._replace(scheme="http").geturl()
        redirected = fetch(first)
        result["redirects"] = [
            {"status": r.status_code, "url": r.url,
             "location": urljoin(r.url, r.headers.get("Location", ""))}
            for r in redirected.history
        ]
        result["http_final_url"] = redirected.url
        result["http_final_status"] = redirected.status_code
    except requests.RequestException as error:
        result["errors"]["redirects"] = str(error)
    try:
        result["security_headers"] = security_headers(url)
        result["security_score"] = score_headers(result["security_headers"])
    except requests.RequestException as error:
        result["errors"]["headers"] = str(error)
    try:
        result["certificate_days_left"] = cert_days_left(host)
    except (OSError, ValueError, KeyError) as error:
        result["errors"]["certificate"] = str(error)
    try:
        robots = fetch_robots(url)
        result["robots_available"] = robots is not None
        result["disallowed_paths"] = disallowed_paths(robots)
    except requests.RequestException as error:
        result["errors"]["robots"] = str(error)
    print(f"=== Raport site: {url} ===")
    for name in ("checked_at", "status", "final_url", "title", "ip", "redirects",
                 "http_final_url", "http_final_status", "security_score",
                 "certificate_days_left", "link_counts", "disallowed_paths", "errors"):
        print(f"{name}: {result[name]}")
    Path("report.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Salvat în report.json")
    return result


if __name__ == "__main__":
    try:
        print("Autotest:", get_status(BASE_URL))
    except requests.RequestException as error:
        print("Autotest nereușit:", error)
        raise SystemExit(1)
