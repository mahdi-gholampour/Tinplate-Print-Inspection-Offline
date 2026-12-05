# Tinplate Print Quality Inspection

**Applied computer vision · Industrial quality inspection · Research prototype**

Phase 1 investigates reference-based print inspection for metal packaging. The long-term objective is to compare printed surfaces with reference artwork, localize print defects and assess color fidelity under controlled imaging conditions.

## Implemented in Phase 1

- **Dataset audit:** validates paired A/B/OUT image and mask triplets, image dimensions, binary masks, expected split counts and archive checksum; detects exact pixel duplicates crossing dataset splits.
- **Synthetic baseline:** generates a reference print design and six controlled cases; converts sRGB to CIELAB and computes pixel-level CIEDE2000 color differences.
- **Evaluation:** produces ground-truth and predicted masks, IoU, false-positive rate, mean color difference and elapsed time.
- **Translation sensitivity:** compares raw images with a known-translation correction to demonstrate the importance of image registration.

## Reproduce the experiment

Python 3 with the dependencies in `requirements.txt` is required.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python phase1.py synthetic --out synthetic_output
```

The script generates the reference image, defect cases, masks and metrics locally.

## Synthetic evaluation

| Case | IoU (raw) | False-positive rate (raw) |
| --- | ---: | ---: |
| Identical | N/A | 0% |
| Ink spot | 1.0000 | 0% |
| Scratch | 1.0000 | 0% |
| Local color change | 0.9949 | 0% |
| Illumination change only | 0.0000 | 72.6794% |
| Translation only | 0.0000 | 11.9093% |

The known translation correction reduced false positives to zero for the synthetic translation case. It uses the ground-truth shift, not automatic image registration.

All 12 experimental rows were reproduced on December 3, 2026, with identical non-timing metrics. See [archived metrics](docs/phase1-results.csv) and [validation details](docs/validation.md).

## Candidate dataset

[Taktpixel2025PD-CD](https://doi.org/10.5281/zenodo.15318946) — documented 5,323 paired samples. The dataset contains scan pairs rather than original digital artwork and is not included in this repository.

```bash
python phase1.py audit /path/to/Taktpixel2025PD-CD.zip --out audit_output
```

The audit writes a summary, per-pair report and cross-split exact duplicate report without modifying the input archive.

## Limitations and next steps

The six cases are synthetic, and the CIEDE2000 threshold of 5 is exploratory, not an industrial acceptance standard. The high illumination-related false-positive rate demonstrates the need for calibrated acquisition and robust comparison. Full dataset qualification, near-duplicate analysis, automatic image registration, validation-based threshold selection and real production-line evaluation remain future work.

No model training, real-world benchmark or production deployment is claimed for Phase 1.

## Repository contents

- `phase1.py` — original Phase 1 source, preserved byte-for-byte.
- `requirements.txt` — Python dependencies.
- `docs/phase1-results.csv` — archived synthetic metrics.
- `docs/validation.md` — reproduction evidence and limitations.

## Visual demo

![Two synthetic inspection cases: target, ground truth, and predicted mask](assets/synthetic-demo.png)

The preview is generated from the actual Phase 1 synthetic outputs (resized and palette-compressed for the README). It is not factory imagery.

## Regression test

Run `python -m unittest -v test_phase1` from the repository root. The test reproduces all 12 rows and checks representative success and failure cases, including illumination sensitivity and the known-translation correction. The test passed locally on December 3, 2026 against the same source blob as this repository.
