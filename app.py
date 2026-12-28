import streamlit as st
from langgraph_workflow import run_release_assessment
import re

st.set_page_config(
    page_title="AI Release Risk Assessment",
    page_icon="📊",
    layout="wide"
)

st.title("AI Release Risk Assessment")
st.caption("Quality Engineering Leadership Dashboard")

st.info(
    "Version 3: LangGraph-orchestrated release risk assessment "
    "with optional AI analysis through a configurable LLM provider. "
    "Risk scoring remains provisional."
)

enable_ai = st.checkbox(
    "Generate AI-Powered Release Analysis",
    value=False,
    help="Uses the configured local AI model to generate a draft assessment."
)
st.subheader("Release Quality Metrics")

col1, col2 = st.columns(2)

with col1:
    test_pass_rate = st.number_input(
        "Test Pass Rate (%)",
        min_value=0.0,
        max_value=100.0,
        value=85.0
    )

    critical_defects = st.number_input(
        "Open Critical Defects",
        min_value=0,
        value=2
    )

    high_defects = st.number_input(
        "Open High-Severity Defects",
        min_value=0,
        value=8
    )

with col2:
    automation_coverage = st.number_input(
        "Automation Coverage (%)",
        min_value=0.0,
        max_value=100.0,
        value=65.0
    )

    production_incidents = st.number_input(
        "Production Incidents (Last 30 Days)",
        min_value=0,
        value=4
    )

if st.button("Assess Release Risk", type="primary"):

    metrics = {
        "test_pass_rate": test_pass_rate,
        "critical_defects": critical_defects,
        "high_defects": high_defects,
        "automation_coverage": automation_coverage,
        "production_incidents": production_incidents
    }

    #result = calculate_release_risk(metrics)

    result = run_release_assessment(
    metrics,
    release_name="E-Commerce Release 2.5",
    enable_ai=enable_ai
)   

    st.divider()
    st.subheader("Release Governance Recommendation")
    st.info(result["recommendation"])

        # Display AI-generated analysis
    if enable_ai:
        st.divider()

        st.subheader("AI-Generated Executive Risk Analysis")

        st.warning(
            "AI-generated draft. Findings and recommendations "
            "must be validated before executive distribution."
        )

        st.write("**AI Review Status:**", result["ai_status"])

        formatted_analysis = re.sub(
    r"<br\s*/?>",
    "\n\n",
    result["ai_analysis"],
    flags=re.IGNORECASE
)

    st.markdown(formatted_analysis)

    # AI Quality Gate Results
    st.divider()

    st.subheader("AI Quality Gate Results")

    validation_status = result["validation_status"]

    st.write("**Validation Status:**", validation_status)

    if validation_status == "FLAGGED_FOR_REVIEW":
            st.error(
                "Potential issues detected in the AI-generated report."
            )

    elif validation_status == "NO_RULE_VIOLATIONS_DETECTED":
            st.warning(
                "No known rule violations detected. "
                "Human review is still required."
            )

    else:
        st.info(
            "AI validation was not completed."
        )

    if result["validation_findings"]:
        st.write("**Validation Findings:**")

        for issue in result["validation_findings"]:
            st.write(f"⚠️ {issue}")

    score_col, level_col = st.columns(2)

    with score_col:
        st.metric(
            label="Overall Risk Score",
            value=f"{result['risk_score']}/100"
        )

    with level_col:
        st.metric(
            label="Risk Classification",
            value=result["risk_level"]
        )

    if result["risk_level"] == "HIGH":
        st.error("HIGH RISK: Release requires immediate attention.")

    elif result["risk_level"] == "MEDIUM":
        st.warning("MEDIUM RISK: Review identified quality concerns.")

    else:
        st.success("LOW RISK: No major risks identified by current rules.")

    st.subheader("Identified Risk Factors")

    if result["findings"]:
        for finding in result["findings"]:
            st.write(f"⚠️ {finding}")
    else:
        st.success("No risk factors identified.")

    st.caption(
        "Risk scores are illustrative and do not constitute "
        "an automatic release approval decision."
    )