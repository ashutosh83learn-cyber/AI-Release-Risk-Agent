import json
from typing import TypedDict

from langgraph.graph import StateGraph, START, END

from risk_engine import calculate_release_risk
from llm_client import generate_ai_analysis, check_llm_readiness
from ai_evaluator import evaluate_ai_response


# STEP 1: Define shared workflow state

class ReleaseState(TypedDict):
    release_name: str
    metrics: dict
    risk_score: int
    risk_level: str
    findings: list[str]
    recommendation: str
    ai_analysis: str
    ai_status: str
    enable_ai: bool
    validation_status: str
    validation_findings: list[str]
    llm_ready: bool
    llm_message: str


# STEP 2: Calculate release risk

def assess_risk(state: ReleaseState):

    result = calculate_release_risk(state["metrics"])

    return {
        "risk_score": result["risk_score"],
        "risk_level": result["risk_level"],
        "findings": result["findings"]
    }


# STEP 3: Conditional routing

def route_risk(state: ReleaseState):

    return state["risk_level"]


# STEP 4: Low-risk workflow

def low_risk_node(state: ReleaseState):

    return {
        "recommendation":
        "Standard release reporting is sufficient. "
        "Continue routine monitoring."
    }


# STEP 5: Medium-risk workflow

def medium_risk_node(state: ReleaseState):

    return {
        "recommendation":
        "Additional risk analysis and targeted regression "
        "testing are recommended before release approval."
    }


# STEP 6: High-risk workflow

def high_risk_node(state: ReleaseState):

    return {
        "recommendation":
        "Escalate to QE leadership. Review critical defects, "
        "test failures, and production stability before "
        "making a release decision."
    }


# STEP 7: Determine whether AI analysis is required

def route_ai(state: ReleaseState):

    if state["enable_ai"]:
        return "generate_ai_analysis"

    return "end"

# LLM READINESS CHECK NODE

def llm_readiness_node(state: ReleaseState):

    result = check_llm_readiness()

    return {
        "llm_ready": result["ready"],
        "llm_message": result["message"]
    }


# ROUTE BASED ON LLM READINESS

def route_llm_readiness(state: ReleaseState):

    if state["llm_ready"]:
        return "ready"

    return "unavailable"


# HANDLE UNAVAILABLE LLM

def llm_unavailable_node(state: ReleaseState):

    return {
        "ai_status": "FAILED - LLM_UNAVAILABLE",
        "ai_analysis": (
            "AI analysis was not generated because the "
            "configured LLM provider is unavailable."
        ),
        "validation_status": "NOT_EVALUATED",
        "validation_findings": [
            state["llm_message"]
        ]
    }

# STEP 8: AI Analysis Node

def ai_analysis_node(state: ReleaseState):

    evidence = {
        "release_name": state["release_name"],
        "metrics": state["metrics"],
        "provisional_risk_score": state["risk_score"],
        "provisional_risk_level": state["risk_level"],
        "risk_findings": state["findings"],
        "governance_recommendation": state["recommendation"]
    }

    prompt = f"""
You are assisting a Director of Quality Engineering.

Analyze the following release assessment.

SOURCE EVIDENCE:
{json.dumps(evidence, indent=2)}

Generate a concise executive risk analysis.

Provide:

1. Executive Summary
2. Top Three Quality Concerns
3. Potential Business Impact
4. Recommended Mitigation Actions
5. Missing Evidence or Questions for Leadership

IMPORTANT RULES:

- Use only the supplied evidence.
- Do not invent metrics, defects, or incidents.
- Do not confuse test pass rate with test coverage.
- A test pass rate of 85% does not mean 15% of
  the software is untested.
- Do not recommend 100% automation as a universal target.
- Do not assume security breaches or financial losses.
- Distinguish confirmed facts from potential impacts.
- Do not independently approve a release.
- Treat the risk score as provisional, not as a
  probability of production failure.
- Keep the response concise.
"""

    try:

        analysis = generate_ai_analysis(prompt)

        if not analysis.strip():
            raise ValueError("The AI model returned an empty response.")

        return {
            "ai_analysis": analysis,
            "ai_status": "DRAFT - HUMAN REVIEW REQUIRED"
        }

    except Exception as error:

        return {
            "ai_analysis": (
                "AI analysis could not be generated. "
                "The deterministic risk assessment remains available."
            ),
            "ai_status": "FAILED - " + type(error).__name__
        }
    
# AI QUALITY GATE NODE

def ai_quality_gate_node(state: ReleaseState):

    # Do not evaluate an unavailable AI response
    if state["ai_status"].startswith("FAILED"):
        return {
            "validation_status": "NOT_EVALUATED",
            "validation_findings": [
                "AI generation failed. Human review is required."
            ]
        }

    # Evaluate the AI-generated report
    result = evaluate_ai_response(
        state["metrics"],
        state["ai_analysis"]
    )

    return {
        "validation_status": result["validation_status"],
        "validation_findings": result["validation_findings"]
    }

# STEP 9: Build LangGraph workflow

workflow = StateGraph(ReleaseState)


# Register nodes

workflow.add_node("assess_risk", assess_risk)

workflow.add_node("low_risk", low_risk_node)

workflow.add_node("medium_risk", medium_risk_node)

workflow.add_node("high_risk", high_risk_node)

workflow.add_node("generate_ai_analysis", ai_analysis_node)

workflow.add_node("llm_readiness", llm_readiness_node)

workflow.add_node("llm_unavailable", llm_unavailable_node)

workflow.add_node("ai_quality_gate", ai_quality_gate_node)


# Entry point

workflow.add_edge(START, "assess_risk")


# Conditional risk routing

workflow.add_conditional_edges(
    "assess_risk",
    route_risk,
    {
        "LOW": "low_risk",
        "MEDIUM": "medium_risk",
        "HIGH": "high_risk"
    }
)


# Route each risk workflow to AI analysis or END

for node in ["low_risk", "medium_risk", "high_risk"]:

    workflow.add_conditional_edges(
        node,
        route_ai,
        {
            "generate_ai_analysis": "llm_readiness",
            "end": END
        }
    )


# LLM readiness routing
# IMPORTANT: This is OUTSIDE the for loop

workflow.add_conditional_edges(
    "llm_readiness",
    route_llm_readiness,
    {
        "ready": "generate_ai_analysis",
        "unavailable": "llm_unavailable"
    }
)


# End workflow if LLM is unavailable

workflow.add_edge("llm_unavailable", END)


# Send AI-generated analysis to Quality Gate

workflow.add_edge(
    "generate_ai_analysis",
    "ai_quality_gate"
)


# Finish after Quality Gate

workflow.add_edge(
    "ai_quality_gate",
    END
)


# Compile graph

release_risk_graph = workflow.compile()


# STEP 10: Execute workflow

def run_release_assessment(
    metrics,
    release_name="Sample Release",
    enable_ai=False
):

    initial_state = {
        "release_name": release_name,
        "metrics": metrics,
        "risk_score": 0,
        "risk_level": "",
        "findings": [],
        "recommendation": "",
        "ai_analysis": "",
        "ai_status": "NOT REQUESTED",
        "enable_ai": enable_ai,
        "validation_status": "NOT_EVALUATED",
        "validation_findings": [],
        "llm_ready": False,
        "llm_message": "NOT CHECKED",
    }

    return release_risk_graph.invoke(initial_state)


# STEP 11: Test workflow independently

if __name__ == "__main__":

    sample_metrics = {
        "test_pass_rate": 85,
        "critical_defects": 2,
        "high_defects": 8,
        "automation_coverage": 65,
        "production_incidents": 4
    }

    result = run_release_assessment(
        sample_metrics,
        release_name="E-Commerce Release 2.5",
        enable_ai=True
    )

    print("\nRELEASE RISK ASSESSMENT")
    print("-----------------------")

    print("Release:", result["release_name"])
    print("Risk Score:", result["risk_score"])
    print("Risk Level:", result["risk_level"])

    print("\nFindings:")

    for finding in result["findings"]:
        print("-", finding)

    print("\nGovernance Recommendation:")
    print(result["recommendation"])

    print("\nAI Analysis Status:")
    print(result["ai_status"])

    print("\nAI Generated Analysis:")
    print(result["ai_analysis"])

    print("\nLLM Readiness:")
    print(result["llm_message"])

    print("\nAI Quality Gate Status:")
    print(result["validation_status"])

    print("\nAI Quality Gate Findings:")

    for issue in result["validation_findings"]:
        print("-", issue)