"""Build the searchable index from the Ministry's consolidated 2026 Annex 4 PDF.

Usage: python tools/build_nomenclatore_2026.py annex4.pdf nomenclatore-index.json
Requires poppler's pdftotext. The PDF remains the authoritative source.
"""
import json
import re
import subprocess
import sys

source, destination = sys.argv[1:3]
pages = subprocess.check_output(['pdftotext', '-layout', source, '-'], text=True).split('\f')
code_line = re.compile(r'^\s{0,7}(?:(?:H|R|MR)\s+)?((?:\d{2}\.[0-9A-Z]+(?:\.[0-9A-Z]+)?|G[123]\.\d+))(?:\s+|$)')
items = []
seen = set()
for page_number, page in enumerate(pages, 1):
    lines = page.splitlines()
    for pos, line in enumerate(lines):
        match = code_line.match(line)
        if not match:
            continue
        code = match.group(1)
        if code in seen:
            raise ValueError(f'Duplicate code {code} on page {page_number}')
        # Descriptions can wrap before or after the code in this rotated PDF.
        # Index only codes/pages; a mismatched clinical description is unsafe.
        items.append({'code': code, 'page': page_number})
        seen.add(code)

data = {
    'source': 'Ministero della Salute · DPCM LEA 12 gennaio 2017, Allegato 4 aggiornato al 2026',
    'sourceDate': '2026-10-01',
    'sourceUrl': 'https://www.salute.gov.it/new/it/tema/livelli-essenziali-di-assistenza/il-dpcm-e-gli-allegati/',
    'pdfUrl': 'https://www.salute.gov.it/new/sites/default/files/Allegato%204%20Nomenclatore%20prestazioni%20di%20assistenza%20specialistica%20ambulatoriale.pdf',
    'items': items,
}
with open(destination, 'w', encoding='utf-8') as output:
    json.dump(data, output, ensure_ascii=False, separators=(',', ':'))
print(len(items))
