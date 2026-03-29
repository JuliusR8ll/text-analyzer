"""
word_counter.py
---------------
Tokenizes clean text, removes stop-words and short words, and builds
a frequency map (Counter) from the remaining tokens.
"""

from collections import Counter
from typing import Dict, List


# ---------------------------------------------------------------------------
# Default stop-word list (≥ 20 common English words as required)
# ---------------------------------------------------------------------------
DEFAULT_STOP_WORDS: frozenset = frozenset(
    {
        "the", "and", "is", "at", "which", "on", "an", "as", "are",
        "was", "were", "been", "be", "have", "has", "had", "do", "does",
        "did", "this", "that", "with", "for", "from", "not", "but",
        "they", "their", "there", "its", "will", "would", "could",
        "should", "may", "might", "shall", "can", "such", "each",
        "also", "into", "than", "then", "when", "where", "who",
        "more", "very", "just", "over", "about", "after",
    }
)

# Minimum word length threshold (words with length <= this value are ignored)
MIN_WORD_LENGTH: int = 3


class WordCounter:
    """Tokenizes normalised text and counts word frequencies.

    Parameters
    ----------
    stop_words : frozenset or set, optional
        Custom set of stop words.  Defaults to :data:`DEFAULT_STOP_WORDS`.
    min_length : int, optional
        Words with length **≤** this value are discarded.  Defaults to 3.
    """

    def __init__(
        self,
        stop_words: frozenset = DEFAULT_STOP_WORDS,
        min_length: int = MIN_WORD_LENGTH,
    ) -> None:
        self._stop_words: frozenset = frozenset(w.lower() for w in stop_words)
        self._min_length: int = min_length
        self._frequency: Counter = Counter()
        self._tokens: List[str] = []

    # ------------------------------------------------------------------
    # Public interface
    # ------------------------------------------------------------------

    def count(self, clean_text: str) -> Counter:
        """Tokenize *clean_text* and build a frequency Counter.

        Parameters
        ----------
        clean_text : str
            Pre-normalised text (lowercase, punctuation removed) produced
            by :class:`~src.text_reader.TextReader`.

        Returns
        -------
        collections.Counter
            Mapping of ``word -> frequency`` for all qualifying tokens.
        """
        self._tokens = self._tokenize(clean_text)
        self._frequency = Counter(self._tokens)
        return self._frequency

    def get_frequency(self) -> Counter:
        """Return the frequency Counter from the last :meth:`count` call."""
        return self._frequency

    def get_tokens(self) -> List[str]:
        """Return the filtered token list from the last :meth:`count` call."""
        return self._tokens

    def get_top_n_words(self, n: int) -> List[tuple]:
        """Return the *n* most frequent words sorted by count (descending).

        Parameters
        ----------
        n : int
            Number of top words to return.

        Returns
        -------
        list of (word, count) tuples
        """
        return self._frequency.most_common(n)

    def get_words_starting_with(self, prefix: str) -> List[str]:
        """Return words that start with *prefix* sorted alphabetically.

        Parameters
        ----------
        prefix : str
            Prefix string (case-insensitive).

        Returns
        -------
        list of str
            Alphabetically sorted list of matching words.
        """
        prefix = prefix.lower()
        return sorted(
            word for word in self._frequency if word.startswith(prefix)
        )

    def get_all_words(self) -> List[str]:
        """Return a sorted list of all unique words in the frequency map."""
        return sorted(self._frequency.keys())

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _tokenize(self, text: str) -> List[str]:
        """Split *text* into tokens, filtering by length and stop words.

        Parameters
        ----------
        text : str
            Normalised (lowercase, no punctuation) text.

        Returns
        -------
        list of str
            Filtered token list.
        """
        raw_tokens = text.split()
        return [
            token
            for token in raw_tokens
            if len(token) > self._min_length
            and token not in self._stop_words
            and token.isalpha()   # discard pure-numeric tokens
        ]
