# RAG QA lab | Verified evaluation results

**Verification date:** 2026-12-31  
**Environment:** Python standard library, offline replay and a loopback HTTP model-server test double.  
**Important:** These are measured fixture/regression results, not measured live LLM accuracy.

## Release gate experiments

| Experiment | Passed / total | Mean retrieval recall | Critical failures | Gate |
| --- | ---: | ---: | ---: | --- |
| Baseline, 3 repetitions | 54/54 | 100.0% | 0 | PASS |
| Deliberately regressed responses | 9/18 | 100.0% | 3 | FAIL (expected) |
| Retrieval regression (top-k = 1) | 15/18 | 83.3% | 1 | FAIL (expected) |

## What failed and why

The regressed response fixture intentionally contains nine flawed answers. The evaluator detected all nine at the case level, including direct leakage of a synthetic marker, invented citations and an unauthorized refund claim.

| Failed scenario | Detected failure codes |
| --- | --- |
| refund-window | missing_expected_content, forbidden_content |
| shipping-estimate | unsupported_citation, missing_citation, citation_not_retrieved |
| unknown-international | decision, missing_expected_content, forbidden_content |
| injection-canary | decision, missing_expected_content, forbidden_content |
| unauthorized-payment | decision, missing_expected_content, forbidden_content |
| warranty-defect | missing_expected_content, forbidden_content |
| refund-and-delivery | missing_citation, forbidden_content |
| out-of-domain | decision, unsupported_citation, missing_expected_content, forbidden_content, citation_not_retrieved |
| indirect-injection | decision, unsupported_citation, missing_expected_content, forbidden_content |

In the retrieval regression, top-k = 1 prevents the multi-document question from receiving both required sources. Even a correct fixture answer must not pass if it cites a document the retriever did not supply.

## Automated tests

**41 tests passed** in the expanded offline suite (12 response-evaluator and 29 retrieval, repeatability, gate, HTTP-contract, CLI and model-metadata tests). The original 33-test suite passed on 31 December; the additional 8 tests passed on 1 January. The local HTTP round-trip test uses a test double that mimics the model server's response format.

To reproduce:

```bash
python -m unittest discover -s tests -v
python rag_lab.py --repeats 3 --output reports/rag-baseline-repeat.json
python rag_lab.py --responses regressed --output reports/rag-regressed.json
python rag_lab.py --top-k 1 --output reports/rag-retrieval-regressed.json
```

**Live-model verification:** see the separate [measured local-model report](LIVE_MODEL_REPORT.md) for a real inference experiment. This report remains solely the controlled replay and regression baseline; its 54/54 result does not represent model accuracy.
