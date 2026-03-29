"""
text_reader.py
--------------
Handles reading a plain text file, converting it to lowercase,
and stripping all punctuation (keeping only alphanumeric characters and spaces).
"""

import re
import os


class TextReader:
    """Reads and normalises the content of a plain text file."""

    def __init__(self, file_path: str) -> None:
        """
        Parameters
        ----------
        file_path : str
            Absolute or relative path to the input text file.
        """
        self._file_path = file_path
        self._raw_text: str = ""
        self._clean_text: str = ""

    # ------------------------------------------------------------------
    # Public interface
    # ------------------------------------------------------------------

    def read(self) -> str:
        """Read the file, normalise its content, and return the clean text.

        Returns
        -------
        str
            Lower-cased text with punctuation removed (only alphanumeric
            characters and spaces are retained).

        Raises
        ------
        FileNotFoundError
            If the specified file does not exist.
        IOError
            If the file cannot be opened or read.
        """
        if not os.path.exists(self._file_path):
            raise FileNotFoundError(
                f"Input file not found: '{self._file_path}'"
            )

        with open(self._file_path, "r", encoding="utf-8") as fh:
            self._raw_text = fh.read()

        self._clean_text = self._normalise(self._raw_text)
        return self._clean_text

    def get_raw_text(self) -> str:
        """Return the raw (un-normalised) text that was last read."""
        return self._raw_text

    def get_clean_text(self) -> str:
        """Return the normalised text produced by the last :meth:`read` call."""
        return self._clean_text

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _normalise(text: str) -> str:
        """Lower-case *text* and remove every character that is not
        alphanumeric or a space.

        Parameters
        ----------
        text : str
            Raw input text.

        Returns
        -------
        str
            Normalised text.
        """
        text = text.lower()
        # Replace any character that is NOT a letter, digit, or whitespace
        # with a single space, then collapse multiple spaces.
        text = re.sub(r"[^a-z0-9\s]", " ", text)
        text = re.sub(r"\s+", " ", text).strip()
        return text
