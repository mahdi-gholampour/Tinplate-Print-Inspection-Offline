# Phase 1 validation

## Provenance
The original `phase1.py` from `Print_Inspection_Phase1.zip` was imported without algorithmic changes. Git blob SHA: `25f947d156c15588d7d63650cb24ee9040f8ed77`.

The archived synthetic results are recorded in [phase1-results.csv](phase1-results.csv).

## Independent rerun — 2026-12-03
Command: `python phase1.py synthetic --out synthetic_output`.

Environment: Python 3.13.5, OpenCV 4.13.0, NumPy 2.3.5, Pillow 12.3.0, scikit-image 0.26.0.

All 12 output rows matched the archived results exactly for every field except elapsed time. Runtime varies by environment and is not an industrial latency measurement.

## Scope
This verification concerns the six synthetic cases and their two comparison modes. It does not validate real-world defect detection, color calibration, automatic registration or performance on the complete candidate dataset.

The dataset audit identifies exact pixel duplicates across splits, but not near-duplicates or artwork-level leakage. It assumes matching A/B/OUT filenames and the documented split structure. The complete dataset was not available for this rerun.


## Verified publication scope

A fresh Linux Python 3.12 environment reproduced the 12 archived non-timing rows and passed all three unit tests and `pip check`. The verified direct versions were NumPy 2.5.5, opencv-python 5.1.0.95, Pillow 13.0.0, and scikit-image 0.26.0. The installed closure additionally resolved SciPy, ImageIO, tifffile, packaging, NetworkX and lazy-loader. Review wheel notices separately before bundling binaries. This source-only repository asks reviewers to install the dependencies independently. The [candidate dataset](https://doi.org/10.5281/zenodo.15318946) is an external research input only. The included PNG and metrics are generated synthetic evidence.
