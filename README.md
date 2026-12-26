# AI Release Risk Assessment Agent

A portfolio prototype exploring how deterministic Quality Engineering rules, LangGraph orchestration, and a local language model can support release-risk discussions.

> **Prototype only.** The risk index is illustrative, not a calibrated probability of production failure. AI output is an unapproved draft and must be reviewed before executive distribution.

## What it does

- Collects five release metrics in a Streamlit dashboard.
- Validates inputs and calculates a provisional risk index using Python rules.
- Routes LOW, MEDIUM, and HIGH assessments through LangGraph.
- Optionally generates an executive draft using Qwen 2.5 1.5B via local Ollama.
- Checks provider readiness and preserves the deterministic result if the model is unavailable.
- Applies a limited, rule-based AI Quality Gate and displays its findings.

## Architecture

1. **Streamlit (`app.py`)**: collects metrics and displays the assessment.
2. **LangGraph (`langgraph_workflow.py`)**: invokes risk scoring, selects the risk branch, checks LLM readiness, and optionally invokes generation and evaluation.
3. **Risk Engine (`risk_engine.py`)**: validates metrics, calculates the provisional score, and returns findings.
4. **LLM abstraction (`llm_client.py`)**: selects the configured provider; currently only local Ollama is implemented.
5. **Ollama + Qwen**: generates narrative analysis, not the risk score.
6. **AI evaluator (`ai_evaluator.py`)**: flags selected known errors; it is not a comprehensive factual verifier.

## Current risk rules

| Input | Provisional contribution |
|---|---|
| Test pass rate | `round(100 - test_pass_rate)` |
| At least one open critical defect | +30 |
| More than five open high-severity defects | +20 |
| Automation coverage below 70% | +15 |
| More than three production incidents in the last 30 days | +10 |

Contributions are summed and capped at 100. Classification: **LOW** 0–39, **MEDIUM** 40–69, **HIGH** 70–100.

For illustrative inputs of 85% pass rate, 2 critical defects, 8 high-severity defects, 65% automation coverage, and 4 recent incidents, the index is **90/100 (HIGH)**. These weights and thresholds have **not** been validated against historical outcomes. In particular, pass rate is not test coverage, and automation coverage alone does not establish release readiness.

## Run locally (Windows / PowerShell)

Prerequisites: Python, Ollama, and a downloaded `qwen2.5:1.5b` model.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
ollama pull qwen2.5:1.5b
python -m streamlit run app.py
```

If `requirements.txt` has not yet been generated, create it from the working virtual environment with `python -m pip freeze > requirements.txt`, then review it before committing.

Create a local `.env` (never commit it):

```dotenv
LLM_PROVIDER=ollama
LLM_MODEL=qwen2.5:1.5b
```

Ensure Ollama is running before enabling AI analysis. Leave the AI checkbox off to run deterministic assessment only. The local LLM client requests model unloading after inference (`keep_alive=0`).

## Tests

```powershell
python -m pytest -v
```

The developer reported **10 passing tests** across the risk engine and focused evaluator checks. These tests verify selected implementation behaviors, not business calibration or comprehensive LLM accuracy.

## Limitations

- The risk index uses illustrative thresholds and is **not** a probability of release failure or a release-approval decision.
- Five aggregate inputs omit blocked/not-executed tests, business-critical journey coverage, defect impact, and incident severity.
- The regex-based Quality Gate detects only selected wording patterns. `NO_RULE_VIOLATIONS_DETECTED` does **not** mean the report is factually correct.
- LLM narratives may contain unsupported claims and require human review.
- The current application is local-first; remote Streamlit hosting will not automatically reach Ollama on a user's laptop.
- No implemented human approval workflow, enterprise authentication, or durable audit trail in V1.

## Possible next steps (outside V1)

Detailed execution statuses, business-impact-based release gates, historical calibration, stronger AI evaluation, authenticated review workflows, and enterprise integrations.

## Portfolio note

This project demonstrates an engineering approach to AI-assisted quality governance: separating rule-based calculations from LLM narratives, exposing model-provider boundaries, handling model unavailability, and testing known AI-output failure modes. It is not presented as a production-ready release governance system.
