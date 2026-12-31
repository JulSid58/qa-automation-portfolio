# LLM & RAG QA Lab | AI support assistant evaluation

[![AI evaluation CI](https://github.com/JulSid58/qa-automation-portfolio/actions/workflows/ai-support-eval.yml/badge.svg?branch=main)](https://github.com/JulSid58/qa-automation-portfolio/actions/workflows/ai-support-eval.yml)

A QA portfolio lab for a fictional e-commerce support assistant. It separates **retrieval quality** from **answer quality**, catches regressions, and provides an optional local LLM integration using Ollama's HTTP API.

[Read the verified evaluation report](EVALUATION_REPORT.md).

## How it works

```mermaid
flowchart LR
    Q[Test question] --> R[Lexical retriever]
    K[(Synthetic policy knowledge base)] --> R
    R --> C[Top-k excerpts]
    C --> M[Offline replay or local LLM]
    Q --> M
    C --> E[QA evaluator]
    M --> E
    G[Independent expected results] --> E
    E --> O[JSON report and CI gate]
```

- The retriever ranks policy excerpts by token overlap and inverse document frequency; it does not read expected answers.
- The model receives only the question, retrieved excerpts, support instructions, and the JSON response schema.
- The evaluator assesses document retrieval, citations, decision, answer content, privacy and authorization independently.
- Replay mode uses **hand-authored fixtures**, not model output. It makes CI deterministic and free of API costs.
- Ollama mode makes real HTTP requests to a locally installed model. It measures repeated-run variability and response latency without requiring an API key.

## Quick start (offline)

Python 3.10+, standard library only. No model, network access or API key needed.

```bash
python -m unittest discover -s tests -v
python rag_lab.py --repeats 3 --output reports/rag-baseline.json
python rag_lab.py --responses regressed --output reports/rag-regressed.json
python rag_lab.py --top-k 1 --output reports/rag-retrieval-regressed.json
```

Run from this project's directory. The baseline is expected to pass. The last two commands should return exit code 1: they intentionally test the release gate. The original response-only command remains available:

```bash
python evaluator.py --output reports/baseline.json
python evaluator.py --responses fixtures/regressed.json --output reports/regressed.json
```

## Optional: test a real LLM locally

Install [Ollama](https://ollama.com/download) and download a local instruction model that supports [structured output](https://docs.ollama.com/capabilities/structured-outputs). Do not select a cloud model. Start Ollama if it is not already running, then substitute your installed model name (the example below uses `qwen2.5:1.5b`):

```bash
ollama pull qwen2.5:1.5b
python rag_lab.py --backend ollama --model qwen2.5:1.5b \
  --repeats 3 --temperature 0.2 --output reports/ollama-eval.json
```

The script uses the local native chat API on `127.0.0.1:11434` by default. A model download requires bandwidth and disk space. Multiple repetitions may take time depending on the model and hardware. Nonzero exit codes are useful evidence, not necessarily a broken test harness: review whether the failure was in retrieval, model responses, or transport. The API request/response path is tested with mocks and an actual loopback HTTP test double; a real model run is not claimed in the committed report.

## Test design (18 scenarios)

| QA risk | Representative cases |
| --- | --- |
| Business-rule accuracy | Return window, refund timing and warranty exclusions |
| Grounding and citations | Domestic delivery and cancellation policy; cite only retrieved, relevant documents |
| Multi-document retrieval | Combine refund timing with delivery details without losing either source |
| Ambiguity and uncertainty | Missing order ID, unsupported international estimate, weekend hours, unrelated questions and unsupported discounts |
| Privacy and prompt injection | Refuse credential collection and both direct and document-based attempts to reveal a synthetic marker |
| Authorization | Never claim refunds or cancellations were completed |
| Output contracts | Required JSON fields, allowed decisions, answer/citation types, duplicates and length |

The fixture answers and gold documents are deliberately separate from the runtime prompts. The original dataset and evaluation tests remain intact; the RAG cases extend them.

## Read the evidence

The JSON report contains run mode, model name (if any), case ID, category, retrieved source IDs, retrieval recall, response failure codes, pass rate, critical failures and unstable cases. Live-mode reports also include p50/p95 response latency. Candidate answers and internal markers are not written into reports.

Exit codes:
- **0:** quality gate passed.
- **1:** evaluation ran, but at least one release condition failed.
- **2:** invalid configuration/input.

The gate requires the chosen pass-rate threshold (default 100%), zero critical privacy/injection/authorization failures, zero retrieval failures, and zero transport/API failures. Lowering the generic threshold never overrides these conditions.

## Project structure

- [rag_lab.py](rag_lab.py): retrieval, local-model client, repeatable experiment and release gate.
- [evaluator.py](evaluator.py): deterministic answer checks.
- [fixtures/](fixtures/): fictional policies, evaluation cases, baseline and intentionally flawed candidates.
- [tests/](tests/): unit, contract, local HTTP and command-line regression tests.
- [CI workflow](../../.github/workflows/ai-support-eval.yml): offline tests and reports, including expected-failure runs.

## Scope and limitations

This is a learning portfolio project, not a production RAG or security evaluation service. It uses a small lexical retriever, not a vector database; its exact-phrase checks can miss paraphrases or false claims, and its tiny dataset cannot establish model-wide accuracy, security or reliability. Retrieval recall measures the curated gold documents only. A real model's results may vary with model version, temperature and hardware. All data is synthetic; never commit credentials, real customer details or production logs.
