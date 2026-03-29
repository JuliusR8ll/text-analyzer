"""
statistics_report.py
--------------------
Derives aggregate statistics from a WordCounter instance and can
export a formatted report to a text file.
"""

import os
from collections import Counter
from typing import List, Optional

from word_counter import WordCounter


class StatisticsReport:
    """Computes statistics from a :class:`~src.word_counter.WordCounter`
    and formats / exports the results.

    Parameters
    ----------
    word_counter : WordCounter
        A WordCounter instance on which :meth:`~WordCounter.count` has
        already been called.
    """

    def __init__(self, word_counter: WordCounter) -> None:
        self._wc: WordCounter = word_counter
        self._frequency: Counter = word_counter.get_frequency()
        self._tokens: List[str] = word_counter.get_tokens()

    # ------------------------------------------------------------------
    # Computed properties
    # ------------------------------------------------------------------

    @property
    def total_word_count(self) -> int:
        """Total number of qualifying tokens in the processed text."""
        return len(self._tokens)

    @property
    def unique_word_count(self) -> int:
        """Number of distinct words after filtering."""
        return len(self._frequency)

    @property
    def average_word_length(self) -> float:
        """Mean character length of all qualifying tokens.

        Returns 0.0 when there are no tokens.
        """
        if not self._tokens:
            return 0.0
        return round(sum(len(w) for w in self._tokens) / len(self._tokens), 2)

    @property
    def longest_word(self) -> str:
        """The longest word by character count (first alphabetically on tie)."""
        if not self._frequency:
            return ""
        return max(self._frequency.keys(), key=lambda w: (len(w), w))

    @property
    def most_frequent_word(self) -> str:
        """The word with the highest frequency (first alphabetically on tie)."""
        if not self._frequency:
            return ""
        return max(
            self._frequency.keys(),
            key=lambda w: (self._frequency[w], w),
        )

    @property
    def most_frequent_count(self) -> int:
        """Frequency of the most frequent word."""
        if not self._frequency:
            return 0
        return self._frequency[self.most_frequent_word]

    # ------------------------------------------------------------------
    # Required methods
    # ------------------------------------------------------------------

    def get_top_n_words(self, n: int) -> List[tuple]:
        """Return the top *n* words sorted by frequency descending.

        Parameters
        ----------
        n : int
            Number of words to return.

        Returns
        -------
        list of (word, count) tuples
        """
        return self._wc.get_top_n_words(n)

    def get_words_starting_with(self, prefix: str) -> List[str]:
        """Return all words beginning with *prefix*, sorted alphabetically.

        Parameters
        ----------
        prefix : str
            The prefix to filter by (case-insensitive).

        Returns
        -------
        list of str
        """
        return self._wc.get_words_starting_with(prefix)

    def export_report(self, output_file_path: str) -> None:
        """Write the full statistics report to *output_file_path*.

        The parent directory is created automatically if it does not exist.

        Parameters
        ----------
        output_file_path : str
            Destination file path for the report.
        """
        report_text = self._build_report()

        parent_dir = os.path.dirname(output_file_path)
        if parent_dir:
            os.makedirs(parent_dir, exist_ok=True)

        with open(output_file_path, "w", encoding="utf-8") as fh:
            fh.write(report_text)

        print(f"Report exported to: {output_file_path}")

    def to_string(self) -> str:
        """Return the complete formatted report as a string."""
        return self._build_report()

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _build_report(self) -> str:
        """Assemble and return the formatted report string."""
        sep = "=" * 60
        thin = "-" * 60

        lines = [
            sep,
            "         TEXT DOCUMENT ANALYSIS REPORT",
            sep,
            "",
            "SUMMARY STATISTICS",
            thin,
            f"  Total word count      : {self.total_word_count}",
            f"  Unique word count     : {self.unique_word_count}",
            f"  Average word length   : {self.average_word_length} characters",
            f"  Longest word          : '{self.longest_word}'",
            f"  Most frequent word    : '{self.most_frequent_word}'"
            f" ({self.most_frequent_count} occurrences)",
            "",
            "TOP 20 WORDS BY FREQUENCY",
            thin,
        ]

        top20 = self.get_top_n_words(20)
        for rank, (word, count) in enumerate(top20, start=1):
            bar = "#" * min(count, 40)
            lines.append(f"  {rank:>2}. {word:<20} {count:>5}  {bar}")

        lines += [
            "",
            "WORDS STARTING WITH EACH LETTER (sample: 'a', 's', 't')",
            thin,
        ]
        for prefix in ("a", "s", "t"):
            matching = self.get_words_starting_with(prefix)
            preview = ", ".join(matching[:10])
            suffix = f"  ... (+{len(matching) - 10} more)" if len(matching) > 10 else ""
            lines.append(f"  '{prefix}' — {len(matching)} words: {preview}{suffix}")

        lines += ["", sep, "              END OF REPORT", sep, ""]
        return "\n".join(lines)
