# AI Release Risk Assessment Agent

An AI-assisted Quality Engineering prototype designed to support software release risk assessment and governance discussions.

The application combines deterministic risk evaluation, LangGraph workflow orchestration, and LLM-generated executive analysis.

> This is a portfolio prototype. Its assessments are advisory and do not constitute production release approval.

## Business Problem

Release decisions depend on multiple quality indicators, including test execution results, business-critical functionality, unresolved defects, and production incidents.

Reviewing these indicators and preparing leadership-level assessments can require considerable manual effort.

This project explores how AI-assisted workflows can help consolidate release evidence, identify governance concerns, and prepare executive assessment drafts.

## Solution Architecture

| Component | Responsibility |
|---|---|
| Streamlit | Dashboard for entering release metrics and reviewing assessments |
| Python Risk Engine | Input validation, metric calculations, and governance rules |
| LangGraph | Workflow orchestration and conditional routing |
| LLM Client | Configurable interface for AI model providers |
| Groq Cloud | Hosted LLM inference |
| Ollama + Qwen | Optional local LLM inference |
| AI Quality Gate | Rule-based checks for selected AI-generated errors |
| Pytest | Automated validation |

## Version 2: Key Capabilities

### Test Execution

Captures:
- Planned tests
- Passed tests
- Failed tests
- Blocked tests
- Not-executed tests

Automatically calculates:
- Execution coverage
- Test pass rate
- Test failure rate

### Test Coverage

Captures:
- Requirements in release scope
- Requirements covered by tests
- Critical business journeys
- Passed and failed critical journeys

Automatically calculates requirements coverage, critical journey coverage, and untested critical journeys.

### Defect Assessment

Captures unresolved defects by severity and identifies release-blocking defects separately.

Release-blocking defects are not double-counted in the total open defect count.

### Production Stability

Captures recent production incidents, including critical and high-severity incidents.

### Release Governance

Version 2 separates assessment findings into:

**Mandatory Governance Gates**
- Unresolved release-blocking defects
- Failed critical business journeys
- Untested critical business journeys

**Supporting Risk Indicators**
- Failed, blocked, and unexecuted tests
- Open defects
- Coverage gaps
- Recent production incidents

The application produces one of three governance statuses:

- `INCOMPLETE_EVIDENCE`
- `ESCALATION_REQUIRED`
- `NO_MANDATORY_GATES_TRIGGERED`

These statuses support governance discussions. They do not automatically approve or reject a release.

## AI-Assisted Analysis

When AI analysis is enabled, the application:

1. Evaluates release evidence using Python rules.
2. Uses LangGraph to select the governance workflow.
3. Checks LLM availability.
4. Sends the assessment evidence to the configured model.
5. Generates an executive analysis draft.
6. Evaluates selected AI-generated statements using the AI Quality Gate.

The LLM does not determine release approval.

## AI Quality Gate

The AI Quality Gate checks selected known problems, including:

- Confusion between test pass rate and test coverage
- Unsupported universal automation targets
- Selected unsupported security claims
- Incorrect critical journey failure counts
- Incorrect failed-test counts
- Missing report sections

The evaluator is rule-based and does not detect every possible hallucination.

`NO_RULE_VIOLATIONS_DETECTED` does not establish factual accuracy.

AI-generated reports require human review before executive distribution.

## Running the Application Locally

### Prerequisites

- Python
- Project dependencies from `requirements.txt`
- Groq API access or a local Ollama installation

### Installation

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Groq Configuration

Create a local `.env` file:

```dotenv
LLM_PROVIDER=groq
LLM_MODEL=openai/gpt-oss-20b
GROQ_API_KEY=your_api_key
```

Never commit API keys to GitHub.

### Run Version 2

```powershell
python -m streamlit run app_v2.py
```

### Run Version 1

```powershell
python -m streamlit run app.py
```

For local Ollama inference, configure the provider as `ollama`, select an installed model, and ensure the Ollama service is running.

## Automated Testing

Execute:

```powershell
python -m pytest -v
```

The Version 2 development branch has completed 24 passing automated tests covering selected risk-engine and AI-evaluator behaviors.

Passing tests do not establish that every AI-generated statement is accurate.

## Version 1 vs Version 2

| Capability | Version 1 | Version 2 |
|---|---|---|
| Release inputs | Five aggregate metrics | Detailed release evidence |
| Test pass rate | Manual percentage | Automatically calculated |
| Automation coverage | Primary risk input | Replaced by execution and business coverage |
| Risk assessment | Provisional numerical index | Governance gates and supporting indicators |
| LangGraph routing | LOW / MEDIUM / HIGH | Governance status |
| AI-generated analysis | Supported | Supported |
| AI Quality Gate | Basic checks | Additional count-validation checks |

## Known Limitations

- Governance rules are prototype policies, not universal industry standards.
- The assessment has not been calibrated against historical release outcomes.
- Nonfunctional testing evidence is not comprehensively captured.
- The AI Quality Gate performs selected rule-based checks, not complete factual verification.
- Human review is required before executive distribution.
- Enterprise authentication, approval workflows, and durable audit records are not implemented.

## Project Status

Version 1 is published as a working prototype.

Version 2 is under development and has been validated locally using synthetic release data.

The project demonstrates an approach to combining Quality Engineering governance principles with AI-assisted analysis while keeping deterministic decisions separate from LLM-generated explanations.