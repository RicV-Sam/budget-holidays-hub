import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from standardise_site_shell import repair_place_name_encoding


class EncodingTests(unittest.TestCase):
    def test_recovers_mixed_windows_and_latin1_bytes(self):
        self.assertEqual(repair_place_name_encoding('G\xc5\u201a\xc3\xb3wny Ba\xc4\x8dvice'), 'Główny Bačvice')

    def test_preserves_correct_accents_and_unrelated_markup(self):
        correct = '<p>Åland, César, Gruž, Varoš, Ħaġar, Sacré-Cœur, £25</p>'
        self.assertEqual(repair_place_name_encoding(correct), correct)

    def test_idempotent(self):
        fixed = repair_place_name_encoding('Bel\xc3\xa9m')
        self.assertEqual(fixed, 'Belém')
        self.assertEqual(repair_place_name_encoding(fixed), fixed)


if __name__ == '__main__':
    unittest.main()
