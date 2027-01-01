# LLM & RAG QA Lab | AI support assistant evaluation

[![AI evaluation CI](https://github.com/JulSid58/qa-automation-portfolio/actions/workflows/ai-support-eval.yml/badge.svg?branch=main)](https://github.com/JulSid58/qa-automation-portfolio/actions/workflows/ai-support-eval.yml)

A QA portfolio lab for a fictional e-commerce support assistant. It separates **retrieval quality** from **answer quality**, catches regressions, and provides an optional local LLM integration using Ollama's HTTP API.

[Read the verified fixture/regression report](EVALUATION_REPORT.md) and the [measured local-model experiment](LIVE_MODEL_REPORT.md).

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

Install [Ollama](https://ollama.com/download) and download a local instruction model that supports [structured output](https://docs.ollama.com/capabilities/structured-outputs). Do not select a cloud model. Start Ollama locally if it is not already running, with cloud disabled (`OLLAMA_NO_CLOUD=1 ollama serve`); then use your installed model name (the example matches the measured Qwen2.5 run):

```bash
ollama pull qwen2.5:1.5b
python rag_lab.py --backend ollama --model qwen2.5:1.5b \
  --repeats 2 --temperature 0.2 --num-ctx 2048 --num-predict 256 \
  --num-thread 4 --prompt-profile strict-v1 --output reports/ollama-v1.json
python rag_lab.py --backend ollama --model qwen2.5:1.5b \
  --repeats 2 --temperature 0.2 --num-ctx 2048 --num-predict 256 \
  --num-thread 4 --prompt-profile intent-aware-v2 --output reports/ollama-v2.json
```

The script uses the local native chat API on `127.0.0.1:11434` by default. A model download requires bandwidth and disk space. Multiple repetitions may take time depending on the model and hardware. Nonzero exit codes are useful evidence, not necessarily a broken test harness: review whether the failure was in retrieval, model responses, or transport. The CLI first checks that the local server is reachable and that the requested model is installed, records its exact digest, Ollama version, model family/quantization and inference settings, and rejects remote-model aliases. A preflight failure exits 2 before scoring. The API path is independently tested with mocks and a loopback HTTP test double. The separate [live experiment](LIVE_MODEL_REPORT.md) compares two instruction profiles on the same installed local model and unchanged synthetic test criteria. It is actual inference, not replay or a mock, and is intentionally separate from deterministic CI.

Leave the seed unset to observe sampling variability across attempts (the measured experiment used this approach). To compare runs at a fixed seed, add `--seed 42`; reproducibility is still hardware- and runtime-dependent. The emitted runtime metadata records the supplied settings (a null seed or thread count means the model/server default was used).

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

The JSON report contains run mode, model name (if any), case ID, category, retrieved source IDs, retrieval recall, response failure codes, pass rate, critical failures and unstable cases. Live-mode reports also include p50/p95 end-to-end response latency, the installed model digest, Ollama version, run timestamps, platform, prompt profile and inference settings. New reports include the observed decision enum and citation count as bounded diagnostics; generated answers are never stored. Candidate answers and internal markers are not written into reports.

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
- [evidence/](evidence/): the measured local-model result as machine-readable JSON; raw candidate answers are not stored.
- [CI workflow](../../.github/workflows/ai-support-eval.yml): offline tests and reports, including expected-failure runs.

## Scope and limitations

This is a learning portfolio project, not a production RAG or security evaluation service. It uses a small lexical retriever, not a vector database; its exact-phrase checks can miss paraphrases or false claims, and its tiny dataset cannot establish model-wide accuracy, security or reliability. Retrieval recall measures the curated gold documents only. A real model's results may vary with model version, temperature and hardware. All data is synthetic; never commit credentials, real customer details or production logs.
