"""Raportul final: numai status 200, in ordinea descrescatoare a duratei."""
import json
from pathlib import Path
from httptools import PATHS, report


def main():
    rezultate = []
    for cale in PATHS:
        rezultat = report(cale)
        rezultat['path'] = cale
        rezultate.append(rezultat)
    reusite = [rezultat for rezultat in rezultate if rezultat['status'] == 200]
    reusite.sort(key=lambda rezultat: rezultat['seconds'], reverse=True)
    for rezultat in reusite:
        print(f"{rezultat['path']} -> 200, {rezultat['seconds']:.3f} secunde")
    print(f'Reusite: {len(reusite)} | Esuate: {len(rezultate) - len(reusite)}')
    cale_raport = Path(__file__).with_name('report.json')
    cale_raport.write_text(json.dumps(rezultate, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    return rezultate


if __name__ == '__main__':
    main()
