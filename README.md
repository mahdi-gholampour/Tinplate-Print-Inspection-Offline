# Tinplate Print Inspection Offline

Compare a printed metal package with its reference artwork. A print-quality engineer can inspect the localized evidence behind a flag and see when lighting or alignment makes a simple color threshold unreliable.

[Read the two cases](#what-the-inspection-shows) · [Measured CSV](docs/showcase/measured-metrics.csv) · [Engineering case study](docs/engineering-case-study.md)

**Two controlled inputs, two different conclusions.** An ink spot is localized exactly on the synthetic fixture. A darker exposure alone flags **66,868 non-defect pixels**. Review the acquisition conditions before treating a mask as a print defect.

## What the inspection shows

### Ink spot

![Actual synthetic print experiment showing reference, target, CIEDE2000 map, ground-truth mask, prediction and measured ink-spot result](docs/showcase/ink_spot.webp)

**81 TP · 0 FP · 0 FN · IoU 1.0000.** The target contains a deliberately added spot with a known mask. [Archived result rows](docs/phase1-results.csv).

### Lighting change without a print defect

![Actual darker target beside the unchanged reference, color difference across the sheet, empty ground truth and 66868 falsely flagged pixels](docs/showcase/illumination_only.webp)

**66,868 FP · 72.6794% false-positive pixel rate.** The ground-truth mask is empty. The change in lighting is enough to trigger the same threshold across much of the image.

Each figure uses full-resolution synthetic outputs from the public run `b70ffb4`: reference, target, per-pixel ΔE00, ground truth, binary prediction and measured result. The preview color scale clips display at ΔE00 12; the threshold and measurements use the actual values. Metrics exclude a 5 px border. All 12 non-timing rows matched the archived CSV on rerun. [Original small gallery](assets/synthetic-demo.png) · [Validation and limitations](docs/validation.md).

## How it works

The paired-image audit checks triplet integrity, dimensions, binary masks and exact cross-split duplicates. For inspection, the tool converts both images to CIELAB, calculates CIEDE2000 and thresholds the difference map at ΔE00 > 5. Ground truth provides IoU and the false-positive rate. A separate controlled case shifts the target by known offsets. Applying the known inverse shift removes the measured false positives in that case.

[Implementation](phase1.py) · [Dataset audit method](ENGINEERING_NOTES.md) · [Technical validation](docs/validation.md)

The research context is Mohammad Mahdi Gholampour’s institute work on tinplate print inspection, including implementation and data and annotation review. The evidence on this page is the packaged synthetic reproduction.

## Evidence & evaluation

| Synthetic condition | Raw IoU | Raw false-positive rate |
|---|---:|---:|
| Ink spot | **1.0000** | 0% |
| Scratch | **1.0000** | 0% |
| Local color change | **0.9949** | 0% |
| Translation only | 0.0000 | 11.9093% |
| Illumination only | 0.0000 | 72.6794% |

Known-shift correction reduced translation-only false positives to zero. All 12 non-timing rows matched the archived results on rerun. These are controlled synthetic outcomes; see [full metrics](docs/phase1-results.csv) and [validation](docs/validation.md).

Work/Codex ran the packaged synthetic experiment and checked the non-timing rows against the archived measurements. The candidate gallery illustrates those runs. Licensing and publication limits for the original research and dependencies are summarized below.

## Architecture

```mermaid
flowchart TB
    A[Reference and target] --> B[CIELAB conversion]
    B --> C[CIEDE2000 map]
    C --> D[Thresholded mask]
    D --> E[IoU and false-positive rate]
    F[Ground-truth mask] --> E
```

**Technology:** Python · NumPy · OpenCV · Pillow · scikit-image · CIELAB/CIEDE2000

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
