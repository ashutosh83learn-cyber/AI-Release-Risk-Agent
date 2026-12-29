import json
from typing import TypedDict

from langgraph.graph import StateGraph, START, END

from risk_engine_v2 import calculate_release_risk_v2
from llm_client import generate_ai_analysis, check_llm_readiness
from ai_evaluator import evaluate_ai_response


# Shared workflow state
class ReleaseStateV2(TypedDict):
    metrics: dict
    assessment: dict
    governance_status: str
    recommendation: str
    enable_ai: bool
    llm_ready: bool
    llm_message: str
    ai_analysis: str
    ai_status: str
    validation_status: str
    validation_findings: list[str]


# 1. Calculate release assessment
def assess_release(state: ReleaseStateV2):

    result = calculate_release_risk_v2(state["metrics"])

    return {
        "assessment": result,
        "governance_status": result["governance_status"]
    }


# 2. Route based on governance status
def route_governance(state: ReleaseStateV2):

    return state["governance_status"]


# 3. Missing evidence workflow
def incomplete_evidence_node(state: ReleaseStateV2):

    return {
        "recommendation": (
            "Release assessment is incomplete. "
            "Provide missing evidence before making "
            "a release governance decision."
        )
    }


# 4. Escalation workflow
def escalation_node(state: ReleaseStateV2):

    return {
        "recommendation": (
            "Mandatory governance conditions have been triggered. "
            "Escalate to QE leadership for review."
        )
    }


# 5. Standard assessment workflow
def standard_node(state: ReleaseStateV2):

    return {
        "recommendation": (
            "No mandatory governance gates were triggered. "
            "Review supporting risk indicators before "
            "making a release decision."
        )
    }


# 6. Decide whether AI should run
def route_ai(state: ReleaseStateV2):

    if state["enable_ai"]:
        return "check_llm"

    return "end"


# 7. Check LLM readiness
def llm_readiness_node(state: ReleaseStateV2):

    result = check_llm_readiness()

    return {
        "llm_ready": result["ready"],
        "llm_message": result["message"]
    }


# 8. Route based on readiness
def route_llm(state: ReleaseStateV2):

    if state["llm_ready"]:
        return "ready"

    return "unavailable"


# 9. Handle unavailable LLM
def llm_unavailable_node(state: ReleaseStateV2):

    return {
        "ai_status": "FAILED - LLM_UNAVAILABLE",
        "ai_analysis": "",
        "validation_status": "NOT_EVALUATED",
        "validation_findings": [
            state["llm_message"]
        ]
    }


# 10. Generate AI analysis
def ai_analysis_node(state: ReleaseStateV2):

    evidence = {
        "release_metrics": state["metrics"],
        "assessment": state["assessment"],
        "governance_recommendation": state["recommendation"]
    }

    prompt = f"""
You are assisting a Director of Quality Engineering.

Analyze the following release evidence:

{json.dumps(evidence, indent=2)}

Provide:

1. Executive Summary
2. Key Quality Concerns
3. Potential Business Impact
4. Recommended Mitigation Actions
5. Missing Evidence or Questions for Leadership

Rules:
- Use only the supplied evidence.
- Do not invent metrics.
- Do not confuse pass rate with test coverage.
- Distinguish confirmed facts from potential impacts.
- Do not invent mandatory release policies.
- Do not automatically approve or reject a release.
- Keep the response concise.
"""

    try:
        analysis = generate_ai_analysis(prompt)

        if not analysis.strip():
            raise ValueError("Empty AI response")

        return {
            "ai_analysis": analysis,
            "ai_status": "DRAFT - HUMAN REVIEW REQUIRED"
        }

    except Exception as error:
        return {
            "ai_analysis": "",
            "ai_status": "FAILED - " + type(error).__name__
        }


# 11. AI Quality Gate
def ai_quality_gate_node(state: ReleaseStateV2):

    if state["ai_status"].startswith("FAILED"):
        return {
            "validation_status": "NOT_EVALUATED",
            "validation_findings": [
                "AI generation failed."
            ]
        }

    result = evaluate_ai_response(
        state["metrics"],
        state["ai_analysis"]
    )

    return {
        "validation_status": result["validation_status"],
        "validation_findings": result["validation_findings"]
    }


# Build workflow
workflow = StateGraph(ReleaseStateV2)

workflow.add_node("assess_release", assess_release)
workflow.add_node("incomplete", incomplete_evidence_node)
workflow.add_node("escalation", escalation_node)
workflow.add_node("standard", standard_node)
workflow.add_node("llm_readiness", llm_readiness_node)
workflow.add_node("llm_unavailable", llm_unavailable_node)
workflow.add_node("ai_analysis", ai_analysis_node)
workflow.add_node("ai_quality_gate", ai_quality_gate_node)

workflow.add_edge(START, "assess_release")

workflow.add_conditional_edges(
    "assess_release",
    route_governance,
    {
        "INCOMPLETE_EVIDENCE": "incomplete",
        "ESCALATION_REQUIRED": "escalation",
        "NO_MANDATORY_GATES_TRIGGERED": "standard"
    }
)

# Optional AI execution
for node in ["incomplete", "escalation", "standard"]:
    workflow.add_conditional_edges(
        node,
        route_ai,
        {
            "check_llm": "llm_readiness",
            "end": END
        }
    )

workflow.add_conditional_edges(
    "llm_readiness",
    route_llm,
    {
        "ready": "ai_analysis",
        "unavailable": "llm_unavailable"
    }
)

workflow.add_edge("llm_unavailable", END)
workflow.add_edge("ai_analysis", "ai_quality_gate")
workflow.add_edge("ai_quality_gate", END)

release_risk_graph_v2 = workflow.compile()


def run_release_assessment_v2(metrics, enable_ai=False):

    initial_state = {
        "metrics": metrics,
        "assessment": {},
        "governance_status": "",
        "recommendation": "",
        "enable_ai": enable_ai,
        "llm_ready": False,
        "llm_message": "NOT CHECKED",
        "ai_analysis": "",
        "ai_status": "NOT REQUESTED",
        "validation_status": "NOT_EVALUATED",
        "validation_findings": []
    }

    return release_risk_graph_v2.invoke(initial_state)


# Independent test
if __name__ == "__main__":

    sample_metrics = {
        "release_name": "E-Commerce Release 2.5",
        "total_planned_tests": 1000,
        "passed_tests": 750,
        "failed_tests": 100,
        "blocked_tests": 50,
        "not_executed_tests": 100,
        "total_requirements": 100,
        "requirements_covered": 90,
        "total_critical_journeys": 10,
        "critical_journeys_passed": 7,
        "critical_journeys_failed": 2,
        "critical_defects": 2,
        "high_defects": 8,
        "medium_defects": 15,
        "low_defects": 20,
        "release_blocking_defects": 2,
        "production_incidents": 4,
        "critical_production_incidents": 1,
        "high_production_incidents": 2
    }

    result = run_release_assessment_v2(
        sample_metrics,
        enable_ai=True
    )

    print("\nRELEASE RISK ASSESSMENT V2")
    print("--------------------------")
    print("Governance Status:", result["governance_status"])
    print("Recommendation:", result["recommendation"])

    print("\nGovernance Gates:")
    for gate in result["assessment"]["governance_gates"]:
        print("-", gate)

    print("\nSupporting Findings:")
    for finding in result["assessment"]["findings"]:
        print("-", finding)

    print("\nLLM Readiness:")
    print(result["llm_message"])

    print("\nAI Analysis Status:")
    print(result["ai_status"])

    print("\nAI Generated Analysis:")
    print(result["ai_analysis"])

    print("\nAI Quality Gate Status:")
    print(result["validation_status"])

    print("\nAI Quality Gate Findings:")

    for issue in result["validation_findings"]:
        print("-", issue)