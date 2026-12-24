#!/usr/bin/env python3
"""
Generate /ru/index.html and /kk/index.html from index.html.

    python3 build/i18n.py

Every string lives in build/strings.json, keyed by the exact English HTML as it
appears in index.html. Each one is asserted present before it is replaced, so if
the English page changes and this file does not, the build fails loudly instead
of shipping a half-translated page. Run it after any copy change to index.html.
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'https://www.sotirios-seridis.com'
LANGS = {'ru': 1, 'kk': 2}
LOCALE = {'ru': 'ru_RU', 'kk': 'kk_KZ'}

src = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
groups = json.load(open(os.path.join(ROOT, 'build', 'strings.json'), encoding='utf-8'))

rows = [r for key, val in groups.items() if not key.startswith('_') for r in val]

# a short key must never be a substring of a longer one, or the first
# replacement silently rewrites part of the second
clash = [(a[0], b[0]) for a in rows for b in rows if a[0] != b[0] and a[0] in b[0]]
if clash:
    print('ERROR - these English keys swallow each other:', file=sys.stderr)
    for a, b in clash:
        print(f'   {a!r}  is inside  {b!r}', file=sys.stderr)
    sys.exit(1)

# fail before writing anything if the English page has drifted
missing = [r[0] for r in rows if r[0] not in src]
if missing:
    print('ERROR — these strings are in strings.json but not in index.html:', file=sys.stderr)
    for m in missing:
        print('   ' + m[:88].replace('\n', '\\n'), file=sys.stderr)
    sys.exit(1)

for code, idx in LANGS.items():
    page = src
    for row in rows:
        page = page.replace(row[0], row[idx])

    # per-language head
    page = page.replace('<html lang="en">', f'<html lang="{code}">', 1)
    page = page.replace(f'<link rel="canonical" href="{BASE}/" />',
                        f'<link rel="canonical" href="{BASE}/{code}/" />', 1)
    page = page.replace(f'<meta property="og:url" content="{BASE}/" />',
                        f'<meta property="og:url" content="{BASE}/{code}/" />', 1)
    page = page.replace('<meta property="og:locale" content="en_US" />',
                        f'<meta property="og:locale" content="{LOCALE[code]}" />', 1)
    page = page.replace('"inLanguage":"en"', f'"inLanguage":"{code}"')
    page = page.replace(f'"url":"{BASE}/","name":"Sotirios Seridis | ',
                        f'"url":"{BASE}/{code}/","name":"Sotirios Seridis | ', 1)
    page = page.replace(f'"@id":"{BASE}/#webpage","url":"{BASE}/"',
                        f'"@id":"{BASE}/{code}/#webpage","url":"{BASE}/{code}/"', 1)

    # the active option in the language switcher moves
    page = page.replace('<a href="/" class="lang__opt lang__opt--on" hreflang="en" lang="en" aria-current="true">EN</a>',
                        '<a href="/" class="lang__opt" hreflang="en" lang="en">EN</a>', 1)
    label = {'ru': 'RU', 'kk': 'KZ'}[code]
    page = page.replace(f'<a href="/{code}/" class="lang__opt" hreflang="{code}" lang="{code}">{label}</a>',
                        f'<a href="/{code}/" class="lang__opt lang__opt--on" hreflang="{code}" lang="{code}" aria-current="true">{label}</a>', 1)

    # Cyrillic pages preload the Cyrillic subsets, not the Latin ones
    page = page.replace(
        '  <link rel="preload" as="font" type="font/woff2" href="/fonts/literata-latin.woff2" crossorigin />\n'
        '  <link rel="preload" as="font" type="font/woff2" href="/fonts/inter-latin.woff2" crossorigin />',
        '  <link rel="preload" as="font" type="font/woff2" href="/fonts/literata-cyrillic.woff2" crossorigin />\n'
        '  <link rel="preload" as="font" type="font/woff2" href="/fonts/inter-cyrillic.woff2" crossorigin />', 1)

    out_dir = os.path.join(ROOT, code)
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(page)

    left = len(re.findall(r'>(Story|Companies|Content|Book a chat|My story|How I work)<', page))
    print(f'  wrote {code}/index.html  ({len(rows)} strings applied, {left} untranslated markers left)')

print('\ndone — review RU/KK with a native speaker before trusting the copy')
