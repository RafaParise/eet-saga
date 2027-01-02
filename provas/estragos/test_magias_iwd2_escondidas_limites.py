import unittest
import magias_iwd2 as q

class TestEscondidas(unittest.TestCase):
    def _mock_ler(self, content):
        class MockL:
            def ler(self, filename, ext):
                return content.encode('latin-1')
        return MockL()

    def test_2_word_line_includes_magic(self):
        """Original: len>1 (2 words) includes line with '1' in second word. Mutant 2 (>2) would exclude it."""
        content = "h1\nh2\nh3\nmagic 1\n"
        mock_l = self._mock_ler(content)
        result = q.escondidas(mock_l)
        self.assertIn("magic", result)

    def test_1_in_second_word_includes_when_not_in_third_word(self):
        """Original: '1' in [1:] includes line. Mutant 4 requires [2:]."""
        content = "h1\nh2\nh3\nmagic 1 b\n"
        mock_l = self._mock_ler(content)
        result = q.escondidas(mock_l)
        self.assertIn("magic", result)

    def test_1_not_in_excludes_line(self):
        """Original: '1' in [1:] excludes lines without '1'. Mutant 3 (not in) includes them."""
        content = "h1\nh2\nh3\nmagic other\n"
        mock_l = self._mock_ler(content)
        result = q.escondidas(mock_l)
        self.assertEqual(result, set())

if __name__ == "__main__":
    unittest.main()
