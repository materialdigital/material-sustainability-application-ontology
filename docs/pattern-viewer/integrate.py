"""Join generated WIDOCO and pattern documentation under one version root."""

import argparse
import html
import re
from pathlib import Path


NAVIGATION_ID = 'matsus-pattern-navigation'


def add_pattern_navigation(path):
    if not path.is_file():
        return
    source = path.read_text(encoding='utf-8')
    if NAVIGATION_ID in source:
        return
    navigation = (
        f'<nav id="{NAVIGATION_ID}" style="padding:.75rem 1rem;background:#eef5ff;'
        'border-bottom:1px solid #b8cce4;font-family:sans-serif">'
        '<a href="../">Mat.Sus documentation</a> &middot; '
        '<a href="../patterns/">Modelling patterns</a></nav>'
    )
    updated, count = re.subn(r'(<body\b[^>]*>)', r'\1' + navigation, source,
                             count=1, flags=re.I)
    if count != 1:
        raise ValueError(f'No body element found in {path}')
    path.write_text(updated, encoding='utf-8')


def write_landing(root, version):
    label = html.escape(version)
    page = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Mat.Sus documentation - {label}</title>
<style>body{{font-family:sans-serif;max-width:760px;margin:3rem auto;padding:0 1rem}}
li{{margin:.75rem 0}}a{{color:#0657a3}}</style></head>
<body><h1>Mat.Sus documentation</h1><p>Documentation build: <strong>{label}</strong></p>
<ul><li><a href="doc/">Ontology reference (WIDOCO)</a></li>
<li><a href="patterns/">Interactive modelling patterns</a></li></ul></body></html>
'''
    (root / 'index.html').write_text(page, encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('version_root', type=Path)
    parser.add_argument('--version', required=True)
    args = parser.parse_args()
    root = args.version_root.resolve()
    for name in ('index.html', 'index-en.html', 'index-de.html'):
        add_pattern_navigation(root / 'doc' / name)
    write_landing(root, args.version)


if __name__ == '__main__':
    main()
