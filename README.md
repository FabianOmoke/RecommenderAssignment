# RecommenderAssignmentUpdates

## Project status

This repository implements a three-stage pipeline for computing chi-square discriminativeness scores on Amazon review terms.

### Improvements completed

- `job1.py` is a MapReduce stage using `mrjob` for tokenization, stopword filtering, and count aggregation.
- `extract_globals.py` extracts global counts `N` and `C_{category}` from `counts.txt` to broadcast to cluster reducers.
- `job2_mr.py` distributes chi-square computation across the cluster by grouping by term and joining with global counts.
- `job3_mr.py` performs top-75 selection per category and builds the merged dictionary in a two-step MR pipeline.
- `how_to_run.txt` now includes exact Hadoop cluster commands for the full dataset workflow.

## Local testing

The updated pipeline was tested on the development dataset and produced the same final output as the existing expected output.

## Local execution

```bash
python job1.py --stopwords stopwords.txt reviews_devset.json > counts.txt
python job2.py counts.txt > chi2_raw.txt
python job3.py chi2_raw.txt 75 > output.txt
```

## Hadoop cluster execution

```bash
python job1.py --stopwords stopwords.txt hdfs:///dic_shared/amazon-reviews/full/reviewscombined.json > counts.txt
python extract_globals.py counts.txt
python job2_mr.py counts.txt > chi2_raw.txt
python job3_mr.py chi2_raw.txt > output.txt
```

## Notes

- `job1.py` now uses `P|{category}|{term}` for category-term pair keys to avoid ambiguity with underscores.
- `extract_globals.py` is required before `job2_mr.py`.
- `job2_mr.py` and `job3_mr.py` are the new MR-based implementations for cluster-scale execution.
- The devset result was validated to match the previously verified output exactly.
