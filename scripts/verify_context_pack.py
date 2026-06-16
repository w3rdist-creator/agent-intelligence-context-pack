#!/usr/bin/env python3
import csv, json, re, sys
from pathlib import Path
root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('.')
errors = []
md = list(root.rglob('*.md'))
csvs = list(root.rglob('*.csv'))
jsons = list(root.rglob('*.json'))
stems = {p.stem for p in md}
for p in csvs:
    try:
        rows = list(csv.reader(p.open(newline='', encoding='utf-8')))
        if not rows:
            errors.append(f'empty csv: {p}')
    except Exception as e:
        errors.append(f'csv parse {p}: {e}')
for p in jsons:
    try:
        json.loads(p.read_text(encoding='utf-8'))
    except Exception as e:
        errors.append(f'json parse {p}: {e}')
for p in md:
    text = p.read_text(encoding='utf-8', errors='replace')
    for target in re.findall(r'\[\[([^\]|#]+)', text):
        if Path(target).name not in stems and target not in stems:
            errors.append(f'missing wikilink in {p}: [[{target}]]')
secret_pat = re.compile(r'(?i)(api[_-]?key|secret|token|password)\s*[:=]\s*[A-Za-z0-9_./+=-]{12,}|sk-[A-Za-z0-9]{20,}')
for p in list(md) + csvs + list(root.rglob('*.py')):
    text = p.read_text(encoding='utf-8', errors='ignore')
    for i, line in enumerate(text.splitlines(), 1):
        if secret_pat.search(line):
            errors.append(f'secret-like string {p}:{i}')
print(f'markdown={len(md)} csv={len(csvs)} json={len(jsons)} errors={len(errors)}')
for e in errors[:200]:
    print('ERROR', e)
sys.exit(1 if errors else 0)
