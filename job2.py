"""Compute chi-square scores for (category, term) pairs from aggregated counts.

This script reads the output of job1.py (counts.txt) and computes chi-square
scores for each (category, term) pair using a 2x2 contingency table.

Usage: python job2.py <input_counts_file>
Output: Writes to stdout in format: category\t(term, chi2_score)
"""

import json
import sys
from collections import defaultdict


def main():
    # Read all counts from job1 output
    n_total = 0
    category_counts = {}
    term_counts = {}
    pair_counts = {}

    input_file = sys.argv[1] if len(sys.argv) > 1 else "counts.txt"
    
    # Try BOM-safe UTF-8 first, then UTF-8, fallback to UTF-16 for PowerShell output
    encodings = ['utf-8-sig', 'utf-8', 'utf-16']
    file_handle = None
    for enc in encodings:
        try:
            file_handle = open(input_file, 'r', encoding=enc)
            # Try reading first line to check encoding
            first_line = file_handle.readline()
            file_handle.seek(0)
            break
        except UnicodeDecodeError:
            continue
    
    if file_handle is None:
        print("Error: Could not open file with any supported encoding", file=sys.stderr)
        sys.exit(1)
    
    with file_handle:
        for line in file_handle:
            line = line.rstrip("\n")
            if not line:
                continue
            
            parts = line.split("\t", 1)
            if len(parts) != 2:
                continue
            
            try:
                key = json.loads(parts[0])
                value = int(json.loads(parts[1]))
            except (json.JSONDecodeError, ValueError, TypeError):
                continue
            
            if key == "N":
                n_total += value
            elif key.startswith("C_"):
                category = key[2:]
                category_counts[category] = category_counts.get(category, 0) + value
            elif key.startswith("T_"):
                term = key[2:]
                term_counts[term] = term_counts.get(term, 0) + value
            elif key.startswith("P_"):
                payload = key[2:]
                last_sep = payload.rfind("_")
                if last_sep <= 0 or last_sep == len(payload) - 1:
                    continue
                category = payload[:last_sep]
                term = payload[last_sep + 1:]
                pair_key = (category, term)
                pair_counts[pair_key] = pair_counts.get(pair_key, 0) + value
    
    if n_total <= 0:
        return
    
    # Compute chi-square for each (category, term) pair
    results = defaultdict(list)
    
    for (category, term), a_count in pair_counts.items():
        c_count = category_counts.get(category)
        t_count = term_counts.get(term)
        if c_count is None or t_count is None:
            continue
        
        # 2x2 contingency table values
        # A: in category and contains term
        # B: not in category and contains term
        # C: in category and does not contain term
        # D: not in category and does not contain term
        a_val = a_count
        b_val = t_count - a_val
        c_val = c_count - a_val
        d_val = n_total - a_val - b_val - c_val
        
        if b_val < 0 or c_val < 0 or d_val < 0:
            continue
        
        denom = (a_val + b_val) * (c_val + d_val) * (a_val + c_val) * (b_val + d_val)
        if denom == 0:
            continue
        
        # Chi-square association score for (category, term).
        chi2 = (n_total * ((a_val * d_val - b_val * c_val) ** 2)) / float(denom)
        results[category].append((term, chi2))
    
    # Output in MRJob-compatible format
    for category in sorted(results.keys()):
        for term, chi2 in results[category]:
            print(json.dumps(category) + "\t" + json.dumps((term, chi2)))


if __name__ == "__main__":
    main()
