# Phase 1 validation

## Provenance
The project originated in `Print_Inspection_Phase1.zip`. This release preserves `phase1.py` from the reviewed private source at commit `625e11a26faec20062fa707344c0faf05d7571fc`. The preserved file has Git blob SHA `8d1a16dc66a26f514dbfd73e863a6debd52b79bb`.

The archived synthetic results are recorded in [phase1-results.csv](phase1-results.csv).

## Independent rerun — 2026-12-03
Command: `python phase1.py synthetic --out synthetic_output`.

Environment: Python 3.13.5, OpenCV 4.13.0, NumPy 2.3.5, Pillow 12.3.0, scikit-image 0.26.0.

All 12 output rows matched the archived results exactly for every field except elapsed time. Runtime varies by environment and is not an industrial latency measurement.

## Scope
This verification concerns the six synthetic cases and their two comparison modes. It does not validate real-world defect detection, color calibration, automatic registration or performance on the complete candidate dataset.

The dataset audit identifies exact pixel duplicates across splits, but not near-duplicates or artwork-level leakage. It assumes matching A/B/OUT filenames and the documented split structure. The complete dataset was not available for this rerun.


## Verified publication scope

On Linux with Python 3.12, an independent run reproduced all 12 non-timing rows with NumPy 2.3.5, OpenCV 4.13.0.92, Pillow 12.3.0 and scikit-image 0.26.0. `requirements.txt` records the full installed closure. All three tests and `pip check` passed. The synthetic regression test compares every non-timing field with the archived CSV.

The floating dependency versions resolved to OpenCV 5.1.0.95 and changed three rows in the illumination and translation experiments. The verified set is pinned for reproducible evaluation. No algorithm was changed to recover the archived values.

This source-only repository asks reviewers to install dependencies independently. The [candidate dataset](https://doi.org/10.5281/zenodo.15318946) is an external research input only. The included PNG and metrics are generated synthetic evidence.
