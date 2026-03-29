"""
test_analyzer.py
----------------
Unit tests for the Text Document Analyzer.

Run with:
    pytest tests/test_analyzer.py -v

The tests cover:
  - TextReader  : normalisation, missing file, empty file
  - WordCounter : tokenization, stop-word removal, short-word removal,
                  top-N words, prefix filtering, numeric filtering
  - StatisticsReport : computed properties, edge cases, export
"""

import os
import sys
import tempfile
import pytest

# ---------------------------------------------------------------------------
# Ensure the src package is importable when pytest is run from any directory
# ---------------------------------------------------------------------------
_TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
_SRC_DIR = os.path.join(_TESTS_DIR, "..", "src")
if _SRC_DIR not in sys.path:
    sys.path.insert(0, _SRC_DIR)

from text_reader import TextReader            # noqa: E402
from word_counter import WordCounter          # noqa: E402
from statistics_report import StatisticsReport  # noqa: E402


# ===========================================================================
# Helpers
# ===========================================================================

def write_temp_file(content: str, suffix: str = ".txt") -> str:
    """Write *content* to a temporary file and return its path."""
    fd, path = tempfile.mkstemp(suffix=suffix)
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        fh.write(content)
    return path


# ===========================================================================
# TextReader Tests
# ===========================================================================

class TestTextReader:
    """Tests for TextReader.read() and normalisation logic."""

    def test_lowercase_conversion(self):
        path = write_temp_file("Hello World PYTHON")
        reader = TextReader(path)
        result = reader.read()
        assert result == "hello world python"

    def test_punctuation_removal(self):
        path = write_temp_file("Hello, World! It's a test.")
        reader = TextReader(path)
        result = reader.read()
        assert "," not in result
        assert "!" not in result
        assert "'" not in result
        assert "." not in result

    def test_alphanumeric_preserved(self):
        path = write_temp_file("abc123 DEF456")
        reader = TextReader(path)
        result = reader.read()
        assert "abc123" in result
        assert "def456" in result

    def test_multiple_spaces_collapsed(self):
        path = write_temp_file("word1   word2\t\tword3\n\nword4")
        reader = TextReader(path)
        result = reader.read()
        assert "  " not in result  # no double spaces

    def test_empty_file_returns_empty_string(self):
        path = write_temp_file("")
        reader = TextReader(path)
        result = reader.read()
        assert result == ""

    def test_file_not_found_raises(self):
        reader = TextReader("/nonexistent/path/file.txt")
        with pytest.raises(FileNotFoundError):
            reader.read()

    def test_raw_text_preserved(self):
        raw = "Hello, World!"
        path = write_temp_file(raw)
        reader = TextReader(path)
        reader.read()
        assert reader.get_raw_text() == raw

    def test_get_clean_text_matches_read_output(self):
        path = write_temp_file("Testing Clean Text!")
        reader = TextReader(path)
        result = reader.read()
        assert reader.get_clean_text() == result


# ===========================================================================
# WordCounter Tests
# ===========================================================================

class TestWordCounter:
    """Tests for WordCounter.count() and related methods."""

    SAMPLE = (
        "the quick brown fox jumps over the lazy dog "
        "the fox was very quick and the dog barked loudly"
    )

    def test_basic_count(self):
        wc = WordCounter()
        freq = wc.count(self.SAMPLE)
        assert isinstance(freq, dict)
        # 'quick' should appear twice; it passes the length filter (5 chars)
        assert freq.get("quick", 0) == 2

    def test_stop_words_excluded(self):
        wc = WordCounter()
        freq = wc.count(self.SAMPLE)
        for stop in ("the", "and", "was", "very", "over"):
            assert stop not in freq, f"Stop word '{stop}' should be excluded"

    def test_short_words_excluded(self):
        """Words with length <= 3 must be excluded."""
        wc = WordCounter()
        freq = wc.count("cat dog bee tree leaf")
        # 'cat', 'dog', 'bee' have length <= 3 and should be excluded
        assert "cat" not in freq
        assert "dog" not in freq
        assert "bee" not in freq
        # 'tree' (4) and 'leaf' (4) should survive
        assert "tree" in freq
        assert "leaf" in freq

    def test_numeric_tokens_excluded(self):
        wc = WordCounter()
        freq = wc.count("python 12345 programming 9999")
        assert "12345" not in freq
        assert "9999" not in freq
        assert "python" in freq

    def test_empty_text_returns_empty_counter(self):
        wc = WordCounter()
        freq = wc.count("")
        assert len(freq) == 0

    def test_only_stop_words_returns_empty_counter(self):
        wc = WordCounter()
        freq = wc.count("the and is at which on an as are was")
        assert len(freq) == 0

    def test_get_top_n_words(self):
        wc = WordCounter()
        wc.count(self.SAMPLE)
        top3 = wc.get_top_n_words(3)
        assert len(top3) == 3
        # Counts should be descending
        counts = [c for _, c in top3]
        assert counts == sorted(counts, reverse=True)

    def test_get_top_n_words_more_than_vocab(self):
        """Requesting more words than exist should return all words."""
        wc = WordCounter()
        freq = wc.count("elephant giraffe")
        top = wc.get_top_n_words(100)
        assert len(top) == len(freq)

    def test_get_words_starting_with(self):
        wc = WordCounter()
        wc.count("programming python powerful practice prose")
        result = wc.get_words_starting_with("p")
        assert all(word.startswith("p") for word in result)
        assert result == sorted(result)

    def test_get_words_starting_with_no_match(self):
        wc = WordCounter()
        wc.count("hello world")
        result = wc.get_words_starting_with("z")
        assert result == []

    def test_get_words_starting_with_case_insensitive(self):
        wc = WordCounter()
        wc.count("python powerful practice")
        lower = wc.get_words_starting_with("p")
        upper = wc.get_words_starting_with("P")
        assert lower == upper

    def test_tokens_list_populated(self):
        wc = WordCounter()
        wc.count("hello world python programming")
        tokens = wc.get_tokens()
        assert len(tokens) > 0
        assert all(isinstance(t, str) for t in tokens)


# ===========================================================================
# StatisticsReport Tests
# ===========================================================================

class TestStatisticsReport:
    """Tests for StatisticsReport computed properties and export."""

    def _make_report(self, text: str) -> StatisticsReport:
        wc = WordCounter()
        wc.count(text)
        return StatisticsReport(wc)

    def test_total_word_count(self):
        report = self._make_report(
            "programming python language powerful tools"
        )
        assert report.total_word_count == 5

    def test_unique_word_count(self):
        report = self._make_report(
            "python python python language"
        )
        # 'python' (x3) and 'language' (x1) → 2 unique words
        assert report.unique_word_count == 2

    def test_average_word_length(self):
        # 'python' (6) + 'language' (8) = 14 / 2 = 7.0 (but 'python' x3)
        # tokens = ['python','python','python','language'] → (6+6+6+8)/4 = 6.5
        report = self._make_report("python python python language")
        assert isinstance(report.average_word_length, float)
        assert report.average_word_length == 6.5

    def test_longest_word(self):
        report = self._make_report(
            "programming extraordinary python"
        )
        assert report.longest_word == "extraordinary"

    def test_most_frequent_word(self):
        report = self._make_report(
            "python python language python programming"
        )
        assert report.most_frequent_word == "python"
        assert report.most_frequent_count == 3

    def test_empty_text_properties(self):
        report = self._make_report("")
        assert report.total_word_count == 0
        assert report.unique_word_count == 0
        assert report.average_word_length == 0.0
        assert report.longest_word == ""
        assert report.most_frequent_word == ""
        assert report.most_frequent_count == 0

    def test_only_stop_words_properties(self):
        report = self._make_report("the and is at which on an as are was were")
        assert report.total_word_count == 0
        assert report.unique_word_count == 0

    def test_get_top_n_words_delegates(self):
        report = self._make_report(
            "python programming language python powerful"
        )
        top2 = report.get_top_n_words(2)
        assert len(top2) == 2

    def test_get_words_starting_with_delegates(self):
        report = self._make_report(
            "python programming powerful practice"
        )
        result = report.get_words_starting_with("p")
        assert len(result) >= 1
        assert all(w.startswith("p") for w in result)

    def test_export_report_creates_file(self):
        report = self._make_report(
            "python programming language powerful tools"
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            out_path = os.path.join(tmpdir, "test_report.txt")
            report.export_report(out_path)
            assert os.path.exists(out_path)
            with open(out_path, "r", encoding="utf-8") as fh:
                content = fh.read()
            assert "REPORT" in content.upper()

    def test_export_report_creates_parent_dirs(self):
        report = self._make_report("python programming language")
        with tempfile.TemporaryDirectory() as tmpdir:
            out_path = os.path.join(tmpdir, "nested", "dirs", "report.txt")
            report.export_report(out_path)
            assert os.path.exists(out_path)

    def test_to_string_contains_key_labels(self):
        report = self._make_report("python language programming powerful tools")
        output = report.to_string()
        assert "Total word count" in output
        assert "Unique word count" in output
        assert "Average word length" in output
        assert "Longest word" in output
        assert "Most frequent word" in output
