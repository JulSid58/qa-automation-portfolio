# Bug triage verification report

**Date:** 2026-12-31  
**Environment:** Python 3.12, standard library, offline deterministic checks and loopback HTTP test double.  
**34 automated tests passed.** No live-model inference accuracy is claimed.

## Evaluation results

| Experiment | Cases passed | Severity accuracy | Duplicate precision@1 | Duplicate recall@3 | Nonduplicate false positives | Gate |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Baseline | 17/17 | 100.0% | 100.0% | 100.0% | 0 | PASS |
| Deliberately regressed outputs | 12/17 | 94.1% | 88.9% | 88.9% | 1 | FAIL (expected) |
| Retrieval threshold = 0.95 | 9/17 | 100.0% | 100.0% | 11.1% | 0 | FAIL (expected) |

The baseline found the expected top candidate for all nine labeled duplicate cases and returned no candidates for all eight labeled nonduplicates. All 17 expected severity levels and exact quality findings matched. Lower recall at a high threshold demonstrates a real trade-off: suppressing near matches can miss duplicates.

## Seeded output corruption

The intentionally regressed candidate changes five independent outputs. The gate detected each one:

| Scenario | Detected failure |
| --- | --- |
| duplicate-payment | wrong_top_duplicate |
| wide-login-outage | wrong_severity |
| different-area-same-words | wrong_top_duplicate |
| missing-evidence | missed_findings |
| priority-label-not-severity | human_review_missing |

## Reproduce

```bash
python -m unittest discover -s tests -v
python triage.py fixtures/sample_report.json
python evaluate.py --output reports/baseline.json
python evaluate.py --candidate regressed --output reports/regressed.json # expected exit 1
python evaluate.py --threshold 0.95 --output reports/high-threshold.json # expected exit 1
```

**Scope:** All cases and backlog issues are synthetic; the baseline is a rule-based and lexical system, not a learned classifier. The optional Ollama HTTP adapter has schema, transport, redirect and loopback round-trip coverage using a test double. A real local model run is a separate next step. The results do not estimate real-world defect triage accuracy.
