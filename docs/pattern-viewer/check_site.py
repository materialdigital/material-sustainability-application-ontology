"""Validate the assembled versioned documentation site without a browser."""

import argparse
import json
from functools import lru_cache
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


class Document(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.references = []

    def handle_starttag(self, _tag, attrs):
        values = dict(attrs)
        for name in ('id', 'name'):
            if values.get(name):
                self.ids.add(values[name])
        for name in ('href', 'src'):
            if values.get(name):
                self.references.append(values[name])


@lru_cache
def parse(path):
    document = Document()
    document.feed(path.read_text(encoding='utf-8'))
    return document


def split_reference(reference):
    """Parse an HTML reference and return its normalized relative path."""
    parsed = urlsplit(reference)
    # WIDOCO emits Windows-style relative hrefs even when it runs on Linux.
    # Normalize only the path component so queries and fragments retain their
    # URL semantics. Decode first so encoded backslashes cannot bypass the
    # documentation-root traversal guard below.
    path = unquote(parsed.path).replace('\\', '/')
    return parsed, path


def resolve_reference(page, reference, root):
    parsed, path = split_reference(reference)
    if parsed.scheme or parsed.netloc or path.startswith('/'):
        return None
    target = (page.parent / path).resolve() if path else page
    try:
        target.relative_to(root)
    except ValueError as error:
        raise AssertionError(f'{page}: link escapes version root: {reference}') from error
    if target.is_dir():
        target = target / 'index.html'
    assert target.is_file(), f'{page}: missing {reference} -> {target}'
    fragment = unquote(parsed.fragment)
    # WebVOWL uses hash fragments as application routes, not DOM anchors.
    if (fragment and target.suffix.lower() in ('.html', '.htm')
            and '=' not in fragment and ';' not in fragment):
        assert fragment in parse(target).ids, f'{page}: missing fragment {reference}'
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('version_root', type=Path)
    args = parser.parse_args()
    root = args.version_root.resolve()
    manifest = json.loads((Path(__file__).parent / 'patterns.json').read_text(encoding='utf-8'))
    expected = set(manifest)
    required = [root / 'index.html', root / 'doc' / 'index.html',
                root / 'patterns' / 'index.html']
    required += [root / 'patterns' / name / 'index.html' for name in expected]
    missing = [str(path) for path in required if not path.is_file()]
    assert not missing, f'Missing documentation pages: {missing}'
    actual = {path.name for path in (root / 'patterns').iterdir()
              if path.is_dir() and (path / 'index.html').is_file()}
    assert actual == expected, f'Pattern page mismatch: expected {sorted(expected)}, found {sorted(actual)}'

    checked = set()
    pending = list(required)
    while pending:
        page = pending.pop()
        if page in checked:
            continue
        checked.add(page)
        document = parse(page)
        for reference in document.references:
            target = resolve_reference(page, reference, root)
            if target and target.suffix.lower() in ('.html', '.htm') and target not in checked:
                pending.append(target)

    version_links = set(parse(root / 'index.html').references)
    assert {'doc/', 'patterns/'} <= version_links, 'Version landing navigation is incomplete'
    viewer_links = set(parse(root / 'patterns' / 'index.html').references)
    assert '../doc/' in viewer_links, 'Pattern viewer does not link to WIDOCO documentation'
    assert '../patterns/' in set(parse(root / 'doc' / 'index.html').references), (
        'WIDOCO documentation does not link to patterns')
    print(f'PASS static site: {len(expected)} pattern pages, {len(checked)} HTML pages checked')


if __name__ == '__main__':
    main()
