# Text Document Analyzer

A command-line Python application that reads a plain-text file and generates comprehensive word-frequency statistics using clean Object-Oriented Design.

---

## Project Structure

```
text-analyzer/
│
├── src/
│   ├── text_reader.py        # TextReader  – reads & normalises text
│   ├── word_counter.py       # WordCounter – tokenizes & counts word frequencies
│   └── statistics_report.py  # StatisticsReport – computes stats & exports report
│
├── data/
│   └── sample.txt            # Sample input file (500+ words)
│
├── output/
│   └── report.txt            # Auto-generated report (created at runtime)
│
├── tests/
│   └── test_analyzer.py      # pytest unit-test suite
│
├── main.py                   # Entry point with argparse CLI
├── requirements.txt
└── README.md
```

---

## Features

| Feature | Details |
|---|---|
| Text normalisation | Lowercase conversion, punctuation removal |
| Stop-word filtering | 50+ common English stop words excluded |
| Short-word filtering | Words with ≤ 3 characters are ignored |
| Frequency counting | Uses `collections.Counter` |
| Statistics | Total count, unique count, avg length, longest word, most frequent word |
| Top-N words | Sorted by frequency descending |
| Prefix search | Returns matching words sorted alphabetically |
| Report export | Formatted `.txt` report written to disk |
| CLI | Full `argparse`-based interface |

---

## Setup

### Prerequisites

- Python 3.10 or later (uses the `str | None` union syntax)
- `pytest` for running tests

### Install dependencies

```bash
pip install -r requirements.txt
```

> The analyzer itself uses only standard-library modules (`re`, `os`, `sys`, `collections`, `argparse`).  `pytest` is the sole external dependency, required only for tests.

---

## How to Run

### Default run (uses `data/sample.txt`, writes to `output/report.txt`)

```bash
python main.py
```

### Custom input / output paths

```bash
python main.py --input docs/article.txt --output results/my_report.txt
```

### Show top 10 words instead of 20

```bash
python main.py --top 10
```

### Show all words starting with a prefix

```bash
python main.py --prefix pro
```

### All options

```
usage: text-analyzer [-h] [--input FILE] [--output FILE] [--top N] [--prefix PREFIX]

options:
  -h, --help            show this help message and exit
  --input  FILE, -i FILE   Path to the input text file
  --output FILE, -o FILE   Path for the exported report
  --top    N,    -n N      Number of top-frequency words to display (default: 20)
  --prefix PREFIX, -p PREFIX  Show words starting with this prefix
```

---

## Running Tests

```bash
pytest tests/test_analyzer.py -v
```

Expected output (all tests passing):

```
tests/test_analyzer.py::TestTextReader::test_lowercase_conversion       PASSED
tests/test_analyzer.py::TestTextReader::test_punctuation_removal        PASSED
tests/test_analyzer.py::TestTextReader::test_alphanumeric_preserved     PASSED
tests/test_analyzer.py::TestTextReader::test_multiple_spaces_collapsed  PASSED
tests/test_analyzer.py::TestTextReader::test_empty_file_returns_empty_string PASSED
tests/test_analyzer.py::TestTextReader::test_file_not_found_raises      PASSED
...
```

---

## Example Output

```
============================================================
  TEXT DOCUMENT ANALYZER
============================================================
  Input  : data/sample.txt
  Output : output/report.txt
============================================================

[1/3] Reading and normalising file …
      File read successfully. Raw length: 6142 chars.
[2/3] Tokenizing and counting words …
[3/3] Building statistics report …

============================================================
         TEXT DOCUMENT ANALYSIS REPORT
============================================================

SUMMARY STATISTICS
------------------------------------------------------------
  Total word count      : 742
  Unique word count     : 412
  Average word length   : 8.14 characters
  Longest word          : 'chemosynthesis'
  Most frequent word    : 'ecosystems' (12 occurrences)

TOP 20 WORDS BY FREQUENCY
------------------------------------------------------------
   1. ecosystems           12  ############
   2. species              11  ###########
   3. world                10  ##########
  ...

Report exported to: output/report.txt
```

---

## Class Design

### `TextReader`
| Method | Description |
|---|---|
| `read()` | Reads file, normalises text, returns clean string |
| `get_raw_text()` | Returns the original un-modified file content |
| `get_clean_text()` | Returns the normalised text from the last read |

### `WordCounter`
| Method | Description |
|---|---|
| `count(clean_text)` | Tokenizes text and builds frequency Counter |
| `get_top_n_words(n)` | Top N words by frequency (descending) |
| `get_words_starting_with(prefix)` | Words matching prefix, alphabetically sorted |
| `get_frequency()` | Returns the full Counter |
| `get_tokens()` | Returns the filtered token list |

### `StatisticsReport`
| Method / Property | Description |
|---|---|
| `total_word_count` | Total qualifying tokens |
| `unique_word_count` | Distinct words |
| `average_word_length` | Mean character length |
| `longest_word` | Longest word by character count |
| `most_frequent_word` | Word with highest frequency |
| `get_top_n_words(n)` | Delegates to WordCounter |
| `get_words_starting_with(prefix)` | Delegates to WordCounter |
| `export_report(outputFilePath)` | Writes formatted report to file |
| `to_string()` | Returns report as a string |

---

## Constraints Met

- Only standard Python libraries used (`re`, `os`, `sys`, `collections`, `argparse`, `tempfile`)
- Strict OOP — three dedicated classes with single responsibilities
- PEP 8 compliant
- Edge cases handled: empty file, only stop words, short words only, missing file
