"""Regression tests for static documentation reference resolution."""

import tempfile
import unittest
from pathlib import Path

from check_site import parse, resolve_reference, split_reference


class ReferenceResolutionTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name) / 'site'
        self.page = self.root / 'doc' / 'provenance' / 'provenance-en.html'
        self.index = self.root / 'doc' / 'index-en.html'
        self.page.parent.mkdir(parents=True)
        self.page.write_text('<!doctype html><html><body></body></html>', encoding='utf-8')
        self.index.write_text(
            '<!doctype html><html><body><section id="overview"></section></body></html>',
            encoding='utf-8')
        parse.cache_clear()

    def tearDown(self):
        parse.cache_clear()
        self.temporary.cleanup()

    def test_windows_style_relative_path_is_normalized(self):
        parsed, path = split_reference(r'..\index-en.html')
        self.assertEqual('../index-en.html', path)
        self.assertEqual('', parsed.fragment)
        self.assertEqual(self.index, resolve_reference(
            self.page, r'..\index-en.html', self.root))

    def test_normal_relative_path_preserves_url_parsing(self):
        parsed, path = split_reference('../index-en.html?view=full#overview')
        self.assertEqual('../index-en.html', path)
        self.assertEqual('view=full', parsed.query)
        self.assertEqual('overview', parsed.fragment)
        self.assertEqual(self.index, resolve_reference(
            self.page, '../index-en.html?view=full#overview', self.root))

    def test_fragments_are_checked(self):
        self.assertEqual(self.index, resolve_reference(
            self.page, '../index-en.html#overview', self.root))
        with self.assertRaisesRegex(AssertionError, 'missing fragment'):
            resolve_reference(self.page, '../index-en.html#missing', self.root)
        # WebVOWL uses a hash route rather than a DOM identifier.
        self.assertEqual(self.page, resolve_reference(
            self.page, '#opts=editorMode=true;#new_ontology1', self.root))

    def test_unsafe_traversal_is_rejected(self):
        references = (
            '../../../outside.html',
            r'..\..\..\outside.html',
            '..%5c..%5c..%5coutside.html',
        )
        for reference in references:
            with self.subTest(reference=reference):
                with self.assertRaisesRegex(AssertionError, 'link escapes version root'):
                    resolve_reference(self.page, reference, self.root)


if __name__ == '__main__':
    unittest.main()
