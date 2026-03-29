"""
main.py
-------
Entry point for the Text Document Analyzer.

Usage
-----
Default (analyses data/sample.txt and writes output/report.txt):
    python main.py

Custom paths via CLI:
    python main.py --input path/to/file.txt --output path/to/report.txt

Additional options:
    python main.py --top 10
    python main.py --prefix tec
"""

import argparse
import sys
import os

# ---------------------------------------------------------------------------
# Make sure the 'src' package is importable when running main.py directly
# from any working directory.
# ---------------------------------------------------------------------------
_SRC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "src")
if _SRC_DIR not in sys.path:
    sys.path.insert(0, _SRC_DIR)

from text_reader import TextReader          # noqa: E402
from word_counter import WordCounter        # noqa: E402
from statistics_report import StatisticsReport  # noqa: E402

# ---------------------------------------------------------------------------
# Default paths (relative to the project root, i.e. the directory that
# contains this file)
# ---------------------------------------------------------------------------
_PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
DEFAULT_INPUT = os.path.join(_PROJECT_ROOT, "data", "sample.txt")
DEFAULT_OUTPUT = os.path.join(_PROJECT_ROOT, "output", "report.txt")


def build_arg_parser() -> argparse.ArgumentParser:
    """Construct and return the CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="text-analyzer",
        description="Analyse a plain-text file and produce word-frequency statistics.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  python main.py\n"
            "  python main.py --input docs/article.txt --output results/report.txt\n"
            "  python main.py --top 15 --prefix pro\n"
        ),
    )
    parser.add_argument(
        "--input", "-i",
        default=DEFAULT_INPUT,
        metavar="FILE",
        help=f"Path to the input text file (default: {DEFAULT_INPUT})",
    )
    parser.add_argument(
        "--output", "-o",
        default=DEFAULT_OUTPUT,
        metavar="FILE",
        help=f"Path for the exported report (default: {DEFAULT_OUTPUT})",
    )
    parser.add_argument(
        "--top", "-n",
        type=int,
        default=20,
        metavar="N",
        help="Number of top-frequency words to display (default: 20)",
    )
    parser.add_argument(
        "--prefix", "-p",
        default=None,
        metavar="PREFIX",
        help="Show words that start with this prefix",
    )
    return parser


def run_analysis(input_path: str, output_path: str, top_n: int, prefix: str | None) -> None:
    """Execute the full analysis pipeline.

    Parameters
    ----------
    input_path  : str  – path to the input text file
    output_path : str  – destination path for the exported report
    top_n       : int  – how many top words to display
    prefix      : str | None – optional prefix filter to display
    """
    print(f"\n{'='*60}")
    print("  TEXT DOCUMENT ANALYZER")
    print(f"{'='*60}")
    print(f"  Input  : {input_path}")
    print(f"  Output : {output_path}")
    print(f"{'='*60}\n")

    # --- Step 1: Read and clean the text ---
    print("[1/3] Reading and normalising file …")
    reader = TextReader(input_path)
    clean_text = reader.read()
    print(f"      File read successfully. "
          f"Raw length: {len(reader.get_raw_text())} chars.")

    # --- Step 2: Tokenize and count ---
    print("[2/3] Tokenizing and counting words …")
    counter = WordCounter()
    counter.count(clean_text)

    # --- Step 3: Build and display report ---
    print("[3/3] Building statistics report …\n")
    report = StatisticsReport(counter)

    print(report.to_string())

    # Optional prefix query
    if prefix:
        print(f"\nWords starting with '{prefix}':")
        words = report.get_words_starting_with(prefix)
        if words:
            print("  " + ", ".join(words))
        else:
            print(f"  (none found for prefix '{prefix}')")

    # Export report to file
    report.export_report(output_path)


def main() -> None:
    """Parse CLI arguments and launch the analysis."""
    parser = build_arg_parser()
    args = parser.parse_args()

    try:
        run_analysis(
            input_path=args.input,
            output_path=args.output,
            top_n=args.top,
            prefix=args.prefix,
        )
    except FileNotFoundError as exc:
        print(f"\nERROR: {exc}", file=sys.stderr)
        sys.exit(1)
    except OSError as exc:
        print(f"\nERROR writing output: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
