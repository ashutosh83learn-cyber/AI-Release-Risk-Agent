import streamlit as st
from datetime import date

from langgraph_workflow_v2 import run_release_assessment_v2


st.set_page_config(
    page_title="Release Risk Assessment V2",
    page_icon="📊",
    layout="wide"
)

st.title("Release Risk Assessment")
st.caption("Version 2 | Quality Engineering Leadership Dashboard")

st.info(
    "Version 2 evaluates release evidence using mandatory "
    "governance gates and supporting risk indicators. "
    "Numerical risk scoring and AI integration are not yet "
    "connected to this development dashboard."
)


# ==================================================
# SECTION 1: RELEASE INFORMATION
# ==================================================

with st.expander("1. Release Information", expanded=True):

    col1, col2 = st.columns(2)

    with col1:
        release_name = st.text_input(
            "Release Name",
            value="E-Commerce Release"
        )

    with col2:
        release_version = st.text_input(
            "Release Version",
            value="2.5"
        )

    st.date_input(
        "Assessment Date",
        value=date.today(),
        disabled=True
    )


# ==================================================
# SECTION 2: TEST EXECUTION
# ==================================================

with st.expander("2. Test Execution", expanded=True):

    total_planned_tests = st.number_input(
        "Total Planned Tests",
        min_value=0,
        value=1000
    )

    col1, col2 = st.columns(2)

    with col1:
        passed_tests = st.number_input(
            "Passed Tests",
            min_value=0,
            value=750
        )

        failed_tests = st.number_input(
            "Failed Tests",
            min_value=0,
            value=100
        )

    with col2:
        blocked_tests = st.number_input(
            "Blocked Tests",
            min_value=0,
            value=50
        )

        not_executed_tests = st.number_input(
            "Not Executed Tests",
            min_value=0,
            value=100
        )


# ==================================================
# SECTION 3: TEST COVERAGE
# ==================================================

with st.expander("3. Test Coverage", expanded=True):

    col1, col2 = st.columns(2)

    with col1:
        total_requirements = st.number_input(
            "Total Requirements",
            min_value=0,
            value=100
        )

        requirements_covered = st.number_input(
            "Requirements Covered by Tests",
            min_value=0,
            value=90
        )

    with col2:
        total_critical_journeys = st.number_input(
            "Total Critical Business Journeys",
            min_value=0,
            value=10
        )

        critical_journeys_passed = st.number_input(
            "Critical Journeys Passed",
            min_value=0,
            value=7
        )

        critical_journeys_failed = st.number_input(
            "Critical Journeys Failed",
            min_value=0,
            value=2
        )


# ==================================================
# SECTION 4: DEFECT STATUS
# ==================================================

with st.expander("4. Defect Status", expanded=True):

    col1, col2 = st.columns(2)

    with col1:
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

        release_blocking_defects = st.number_input(
            "Release-Blocking Defects",
            min_value=0,
            value=2
        )

    with col2:
        medium_defects = st.number_input(
            "Open Medium-Severity Defects",
            min_value=0,
            value=15
        )

        low_defects = st.number_input(
            "Open Low-Severity Defects",
            min_value=0,
            value=20
        )


# ==================================================
# SECTION 5: PRODUCTION STABILITY
# ==================================================

with st.expander("5. Production Stability", expanded=True):

    production_incidents = st.number_input(
        "Production Incidents (Last 30 Days)",
        min_value=0,
        value=4
    )

    col1, col2 = st.columns(2)

    with col1:
        critical_production_incidents = st.number_input(
            "Critical Production Incidents",
            min_value=0,
            value=1
        )

    with col2:
        high_production_incidents = st.number_input(
            "High-Severity Production Incidents",
            min_value=0,
            value=2
        )

enable_ai = st.checkbox(
    "Generate AI-Powered Release Analysis",
    value=False,
    help="Uses the configured LLM to generate a draft assessment."
)
# ==================================================
# ASSESSMENT
# ==================================================

if st.button("Assess Release Risk", type="primary"):

    metrics = {
        "release_name": release_name,
        "release_version": release_version,
        "total_planned_tests": total_planned_tests,
        "passed_tests": passed_tests,
        "failed_tests": failed_tests,
        "blocked_tests": blocked_tests,
        "not_executed_tests": not_executed_tests,
        "total_requirements": total_requirements,
        "requirements_covered": requirements_covered,
        "total_critical_journeys": total_critical_journeys,
        "critical_journeys_passed": critical_journeys_passed,
        "critical_journeys_failed": critical_journeys_failed,
        "critical_defects": critical_defects,
        "high_defects": high_defects,
        "medium_defects": medium_defects,
        "low_defects": low_defects,
        "release_blocking_defects": release_blocking_defects,
        "production_incidents": production_incidents,
        "critical_production_incidents": critical_production_incidents,
        "high_production_incidents": high_production_incidents,
    }

    try:
        workflow_result = run_release_assessment_v2(
            metrics,
            enable_ai=enable_ai
        )

        result = workflow_result["assessment"]

    except ValueError as error:
        st.error(f"Invalid release data: {error}")
        st.stop()

    st.divider()
    st.subheader("Release Assessment Results")

    # Automatically calculated metrics
    st.markdown("### Test Execution Metrics")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Execution Coverage",
            f"{result['execution_coverage']:.2f}%"
            if result["execution_coverage"] is not None
            else "N/A"
        )

    with col2:
        st.metric(
            "Test Pass Rate",
            f"{result['test_pass_rate']:.2f}%"
            if result["test_pass_rate"] is not None
            else "N/A"
        )

    with col3:
        st.metric(
            "Test Failure Rate",
            f"{result['test_failure_rate']:.2f}%"
            if result["test_failure_rate"] is not None
            else "N/A"
        )

    st.markdown("### Coverage Metrics")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Requirements Coverage",
            f"{result['requirements_coverage']:.2f}%"
            if result["requirements_coverage"] is not None
            else "N/A"
        )

    with col2:
        st.metric(
            "Critical Journey Coverage",
            f"{result['critical_journey_coverage']:.2f}%"
            if result["critical_journey_coverage"] is not None
            else "N/A"
        )

    with col3:
        st.metric(
            "Critical Journeys Not Tested",
            result["critical_journeys_not_tested"]
        )

    st.markdown("### Defect Metrics")

    st.metric(
        "Total Open Defects",
        result["total_open_defects"]
    )

    st.divider()
    st.subheader("Governance Assessment")

    governance_status = result["governance_status"]

    if governance_status == "INCOMPLETE_EVIDENCE":
        st.warning(
            "Assessment incomplete: Required release evidence is missing."
        )

    elif governance_status == "ESCALATION_REQUIRED":
        st.error(
            "Mandatory governance conditions require leadership escalation."
        )

    else:
        st.success(
            "No mandatory governance gates triggered. "
            "This does not constitute release approval."
        )

    st.write("**Governance Status:**", governance_status)

    if result["governance_gates"]:
        st.markdown("### Triggered Governance Gates")

        for gate in result["governance_gates"]:
            st.write(f"⚠️ {gate}")

    if result["missing_evidence"]:
        st.markdown("### Missing Evidence")

        for item in result["missing_evidence"]:
            st.write(f"⚠️ {item}")

    st.markdown("### Supporting Risk Findings")

    if result["findings"]:
        for finding in result["findings"]:
            st.write(f"- {finding}")
    else:
        st.info("No supporting risk findings identified by current rules.")

    if enable_ai:
        st.divider()

        st.subheader("AI-Generated Executive Analysis")

        st.warning(
            "AI-generated draft. Human review required "
            "before executive distribution."
        )

        st.write(
            "**AI Review Status:**",
            workflow_result["ai_status"]
        )

        if workflow_result["ai_status"].startswith("DRAFT"):
            st.markdown(workflow_result["ai_analysis"])
        else:
            st.error(
                "AI analysis was unavailable. "
                "The deterministic assessment remains available."
            )

        st.subheader("AI Quality Gate")

        st.write(
            "**Validation Status:**",
            workflow_result["validation_status"]
        )

        if workflow_result["validation_findings"]:
            for issue in workflow_result["validation_findings"]:
                st.write(f"⚠️ {issue}")
        else:
            st.info(
                "No configured rule violations detected. "
                "This does not establish factual accuracy."
            )
    st.caption(
        "This is a prototype governance assessment. "
        "Results are advisory and require authorized human judgment."
    )
