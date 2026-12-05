# Tinplate Print Quality Inspection — engineering case study

**Status:** restricted Phase 1 research baseline. **Evidence:** controlled synthetic pixel-mask comparisons, independent reproduction of non-timing metrics, original source retained.

[Project overview](../README.md) · [Recorded results](phase1-results.csv) · [Validation](validation.md) · [Setup and audit](../ENGINEERING_NOTES.md)

## 1. Problem

Reference artwork and the image of a printed metal sheet can differ because of real print defects or acquisition effects. A useful review workflow must distinguish localized color deviations and scratches from global illumination and registration error. Phase 1 asks whether an interpretable color-difference baseline behaves correctly under controlled conditions; it does not certify printed product quality.

## 2. Design and tradeoffs

| Concern | Decision | Qualification boundary |
|---|---|---|
| Color difference | Convert paired images to CIELAB and compute CIEDE2000 | Acquisition, color calibration and reference correspondence matter |
| Localization | Threshold pixel differences into a binary mask | Thresholds require representative validation |
| Measurable evidence | Compare with generated ground-truth masks | Synthetic shapes are not real print-defect distribution |
| Nuisance controls | Evaluate translation-only and illumination-only cases | Known-shift correction is not automatic registration |
| Data integrity | Audit matching files, dimensions and exact duplicates | Near duplicates and artwork-level split leakage remain separate checks |

```mermaid
flowchart LR
    A[Reference / target pair] --> B[CIELAB and difference map]
    B --> C[Threshold and mask]
    D[Known synthetic ground truth] --> E[IoU and false-positive rate]
    C --> E
    F[Controlled nuisance variation] --> A
```

## 3. Controlled results

| Condition | Raw IoU | Raw false-positive rate |
|---|---:|---:|
| Ink spot | 1.0000 | 0% |
| Scratch | 1.0000 | 0% |
| Local color change | 0.9949 | 0% |
| Translation only | 0.0000 | 11.9093% |
| Illumination only | 0.0000 | 72.6794% |

All 12 experimental rows were independently reproduced on the stated environment for every non-timing field. Known-shift correction removed translation-only false positives. Illumination variation remains a significant confound; these negative controls are as important as successful positive examples. The complete candidate dataset was not available for the rerun. [Full results](phase1-results.csv) and [validation](validation.md) retain scope.

![Actual controlled synthetic output](../assets/synthetic-demo.png)

## 4. Next qualification gate

Use calibrated image capture, known color references and repeatable illumination; evaluate independent registration rather than supplied ground-truth shift. Reserve artwork families and batches before threshold selection, check near duplicates, compare defect types, false rejects and repeatability under nuisance factors. Validate the final inspection protocol against authorized physical samples with quality-engineering review. Do not convert synthetic IoU to production accuracy.

## 5. Provenance

Original Phase 1 source is unchanged. AI-assisted portfolio documentation, diagrams and verification automation organize and reproduce the recorded evidence without creating new claims about factory performance. All original research materials stay private.
