import sys
import unittest
from tempfile import TemporaryDirectory
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from seo_consistency_audit import MARKDOWN_FORMATTING
from seo_audit import html_files


class FormattingTests(unittest.TestCase):
    def test_printable_blanks_are_not_markdown(self):
        self.assertIsNone(MARKDOWN_FORMATTING.search('<td>________</td><td>________________</td>'))
        self.assertIsNone(MARKDOWN_FORMATTING.search('Dates: ______ Days: ____ Nights: ____'))

    def test_actual_unrendered_markdown_is_detected(self):
        self.assertIsNotNone(MARKDOWN_FORMATTING.search('<p>**Bold words**</p>'))
        self.assertIsNotNone(MARKDOWN_FORMATTING.search('<p>__Bold words__</p>'))

    def test_explicit_artifact_root_is_audited_and_nested_outputs_are_ignored(self):
        with TemporaryDirectory() as directory:
            artifact = Path(directory) / '_site'
            nested = artifact / '_site'
            nested.mkdir(parents=True)
            (artifact / 'index.html').write_text('<h1>Published</h1>', encoding='utf-8')
            (nested / 'index.html').write_text('<h1>Nested output</h1>', encoding='utf-8')
            self.assertEqual(list(html_files(artifact)), [artifact / 'index.html'])


if __name__ == '__main__':
    unittest.main()
