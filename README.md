# Tinplate Print Inspection Offline

[![Offline verification](https://github.com/mahdi-gholampour/Tinplate-Print-Inspection-Offline/actions/workflows/offline-verification.yml/badge.svg?branch=main)](https://github.com/mahdi-gholampour/Tinplate-Print-Inspection-Offline/actions/workflows/offline-verification.yml)

![Engineering overview and recorded evidence](assets/engineering-overview.svg)

A controlled research prototype for comparing printed metal packaging with reference artwork. It studies measurable color differences, localized defect masks and the acquisition effects that can create false alarms.

**[Engineering case study](docs/engineering-case-study.md)** · [Technical setup and dataset audit](ENGINEERING_NOTES.md) · [Metrics](docs/phase1-results.csv) · [Validation](docs/validation.md)

## Engineering highlights

- Paired-image and binary-mask audit with file integrity, dimensions and cross-split exact duplicate checks.
- Pixel-wise CIEDE2000 baseline using CIELAB conversion and thresholded difference maps.
- Controlled ground-truth masks for ink spots, scratches and localized color variation.
- Registration and lighting sensitivity experiments distinguish print deviations from acquisition effects.

## Architecture

```mermaid
flowchart LR
    A[Reference and target] --> B[CIELAB conversion]
    B --> C[CIEDE2000 map]
    C --> D[Thresholded mask]
    D --> E[IoU and false-positive rate]
    F[Ground-truth mask] --> E
```

**Technology:** Python · NumPy · OpenCV · Pillow · scikit-image · CIELAB/CIEDE2000

## Evidence & evaluation

![Actual synthetic outputs: target, ground truth and predicted mask](assets/synthetic-demo.png)

*Controlled synthetic output from the original experiment.*

| Synthetic condition | Raw IoU | Raw false-positive rate |
|---|---:|---:|
| Ink spot | **1.0000** | 0% |
| Scratch | **1.0000** | 0% |
| Local color change | **0.9949** | 0% |
| Translation only | 0.0000 | 11.9093% |
| Illumination only | 0.0000 | 72.6794% |

Known-shift correction reduced translation-only false positives to zero. All 12 non-timing rows matched the archived results on rerun. These are controlled synthetic outcomes; see [full metrics](docs/phase1-results.csv) and [validation](docs/validation.md).

## Reproduce the offline verification

Run from the repository root in an isolated Python 3.12 environment. The requirements are pinned to reproduce the archived non-timing metrics. No research files or live credentials are needed for these software checks.

```bash
python -m pip install -r requirements.txt
python phase1.py synthetic --out synthetic_output
python -m unittest -v test_phase1
```

For full runtime instructions and environment requirements, see [Technical setup and dataset audit](ENGINEERING_NOTES.md) · [Metrics](docs/phase1-results.csv) · [Validation](docs/validation.md).

## Engineering resources

- [Engineering case study](docs/engineering-case-study.md): design tradeoffs and qualification criteria.
- [Evidence and verification](docs/validation.md).
- [Engineering reference](ENGINEERING_NOTES.md): preserved detailed setup and context.
- `make verify`: local verification shortcut (after installing the appropriate dependencies; requires make).

The source and generated fixtures are intended for portfolio review. The independently supplied candidate dataset is optional and is excluded from this repository. Obtain it under its own terms only if you intend to run `phase1.py audit`. This repository distributes no dependency wheels, model weights, factory images, or customer artwork. See [the verified environment](docs/validation.md#verified-publication-scope) for the synthetic run.

## Publication scope

This edition preserves the paired-image audit, the CIEDE2000 inspection baseline, localized defect masks and the synthetic registration and lighting experiments from the research prototype. It starts with a clean history. The shift in the translation fixture is known in advance. The alignment test does not estimate an unknown shift in a production image. No factory accuracy is inferred from these fixtures. This edition excludes the original data and artwork. No open-source license is granted for the project source.
