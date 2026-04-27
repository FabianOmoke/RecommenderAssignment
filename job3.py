"""Build final assignment output from chi-square scores.

This script reads job2 output (chi2_raw.txt), keeps the top-k terms per
category by chi-square score, and writes final lines in the required format:

<category> term1:score1 term2:score2 ...
merged_dict termA termB ...

Usage:
    python job3.py <chi2_input_file> [top_k]

Defaults:
    chi2_input_file = chi2_raw.txt
    top_k = 75
"""

import json
import sys
from collections import defaultdict


def format_score(value):
    """Keep output compact but precise enough for ranking reproducibility."""
    return f"{value:.12g}"


def parse_input(path):
    """Read chi2 lines with UTF-8/UTF-16 fallback for PowerShell redirects."""
    encodings = ["utf-8-sig", "utf-8", "utf-16"]

    last_error = None
    for encoding in encodings:
        try:
            with open(path, "r", encoding=encoding) as handle:
                for raw_line in handle:
                    line = raw_line.rstrip("\n")
                    if not line:
                        continue

                    parts = line.split("\t", 1)
                    if len(parts) != 2:
                        continue

                    try:
                        category = json.loads(parts[0])
                        term, chi2 = json.loads(parts[1])
                    except (json.JSONDecodeError, ValueError, TypeError):
                        continue

                    if not isinstance(category, str) or not isinstance(term, str):
                        continue

                    try:
                        chi2 = float(chi2)
                    except (TypeError, ValueError):
                        continue

                    yield category, term, chi2
            return
        except UnicodeDecodeError as exc:
            last_error = exc
            continue

    raise UnicodeDecodeError(
        "unknown", b"", 0, 1, f"Could not decode input file. Last error: {last_error}"
    )


def main():
    input_file = sys.argv[1] if len(sys.argv) > 1 else "chi2_raw.txt"
    top_k = int(sys.argv[2]) if len(sys.argv) > 2 else 75

    category_terms = defaultdict(list)

    for category, term, chi2 in parse_input(input_file):
        category_terms[category].append((term, chi2))

    merged = set()

    for category in sorted(category_terms.keys()):
        # Sort by score descending, then term ascending for stable tie-breaking.
        ranked = sorted(category_terms[category], key=lambda x: (-x[1], x[0]))
        top_terms = ranked[:top_k]

        merged.update(term for term, _ in top_terms)

        line_parts = [category]
        for term, chi2 in top_terms:
            line_parts.append(f"{term}:{format_score(chi2)}")
        print(" ".join(line_parts))

    print("merged_dict " + " ".join(sorted(merged)))


if __name__ == "__main__":
    main()
