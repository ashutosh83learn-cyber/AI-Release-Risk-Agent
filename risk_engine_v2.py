def calculate_release_risk_v2(metrics):
    """
    Version 2 release risk assessment.

    Evaluates release evidence and governance gates.
    Numerical risk scoring is intentionally deferred.
    """

    required_fields = [
        "release_name",
        "total_planned_tests",
        "passed_tests",
        "failed_tests",
        "blocked_tests",
        "not_executed_tests",
        "total_requirements",
        "requirements_covered",
        "total_critical_journeys",
        "critical_journeys_passed",
        "critical_journeys_failed",
        "critical_defects",
        "high_defects",
        "medium_defects",
        "low_defects",
        "release_blocking_defects",
        "production_incidents",
        "critical_production_incidents",
        "high_production_incidents",
    ]

    # Validate required fields
    for field in required_fields:
        if field not in metrics:
            raise ValueError(
                f"Missing required field: {field}"
            )

    if not isinstance(metrics["release_name"], str) or not metrics["release_name"].strip():
        raise ValueError("Release name is required.")

    # Validate numeric inputs
    for field in required_fields:
        if field == "release_name":
            continue

        value = metrics[field]

        if (
            isinstance(value, bool)
            or not isinstance(value, int)
            or value < 0
        ):
            raise ValueError(
                f"{field} must be a non-negative integer."
            )

    # Validate test execution totals
    total_tests = metrics["total_planned_tests"]

    status_total = (
        metrics["passed_tests"]
        + metrics["failed_tests"]
        + metrics["blocked_tests"]
        + metrics["not_executed_tests"]
    )

    if status_total != total_tests:
        raise ValueError(
            "Passed + Failed + Blocked + Not Executed "
            "must equal Total Planned Tests."
        )

    # Validate requirements coverage
    if metrics["requirements_covered"] > metrics["total_requirements"]:
        raise ValueError(
            "Covered requirements cannot exceed total requirements."
        )

    # Validate critical journeys
    total_journeys = metrics["total_critical_journeys"]

    completed_journeys = (
        metrics["critical_journeys_passed"]
        + metrics["critical_journeys_failed"]
    )

    if completed_journeys > total_journeys:
        raise ValueError(
            "Passed and failed critical journeys cannot "
            "exceed total critical journeys."
        )

    # Validate defect counts
    total_open_defects = (
        metrics["critical_defects"]
        + metrics["high_defects"]
        + metrics["medium_defects"]
        + metrics["low_defects"]
    )

    if metrics["release_blocking_defects"] > total_open_defects:
        raise ValueError(
            "Release-blocking defects cannot exceed total open defects."
        )

    # Validate production incidents
    if (
        metrics["critical_production_incidents"]
        + metrics["high_production_incidents"]
        > metrics["production_incidents"]
    ):
        raise ValueError(
            "Critical and high production incidents "
            "cannot exceed total production incidents."
        )

    # Calculate test execution metrics
    executed_tests = (
        metrics["passed_tests"]
        + metrics["failed_tests"]
    )

    execution_coverage = (
        round(executed_tests / total_tests * 100, 2)
        if total_tests > 0 else None
    )

    pass_rate = (
        round(metrics["passed_tests"] / executed_tests * 100, 2)
        if executed_tests > 0 else None
    )

    failure_rate = (
        round(metrics["failed_tests"] / executed_tests * 100, 2)
        if executed_tests > 0 else None
    )

    requirements_coverage = (
        round(
            metrics["requirements_covered"]
            / metrics["total_requirements"] * 100,
            2
        )
        if metrics["total_requirements"] > 0 else None
    )

    # Critical journey metrics
    journeys_not_tested = total_journeys - completed_journeys

    journey_coverage = (
        round(completed_journeys / total_journeys * 100, 2)
        if total_journeys > 0 else None
    )

    # Mandatory governance gates
    governance_gates = []

    if metrics["release_blocking_defects"] > 0:
        governance_gates.append(
            "Unresolved release-blocking defects require escalation."
        )

    if metrics["critical_journeys_failed"] > 0:
        governance_gates.append(
            "Failed critical business journeys require escalation."
        )

    if journeys_not_tested > 0:
        governance_gates.append(
            "Critical business journeys remain untested."
        )

    # Missing evidence
    missing_evidence = []

    if total_tests == 0:
        missing_evidence.append("No planned test cases provided.")

    if metrics["total_requirements"] == 0:
        missing_evidence.append("Requirements scope is missing.")

    if total_journeys == 0:
        missing_evidence.append(
            "Critical business journey scope is missing."
        )

    # Supporting risk findings
    findings = []

    if metrics["failed_tests"] > 0:
        findings.append("Failed test cases require investigation.")

    if metrics["blocked_tests"] > 0:
        findings.append("Blocked test cases remain unresolved.")

    if metrics["not_executed_tests"] > 0:
        findings.append("Some planned tests have not been executed.")

    if metrics["critical_defects"] > 0:
        findings.append("Critical defects remain open.")

    if metrics["high_defects"] > 0:
        findings.append("High-severity defects remain open.")

    if metrics["production_incidents"] > 0:
        findings.append(
            "Recent production incidents require relevance assessment."
        )

    # Governance status
    if missing_evidence:
        governance_status = "INCOMPLETE_EVIDENCE"

    elif governance_gates:
        governance_status = "ESCALATION_REQUIRED"

    else:
        governance_status = "NO_MANDATORY_GATES_TRIGGERED"

    return {
        "release_name": metrics["release_name"],
        "execution_coverage": execution_coverage,
        "test_pass_rate": pass_rate,
        "test_failure_rate": failure_rate,
        "requirements_coverage": requirements_coverage,
        "critical_journey_coverage": journey_coverage,
        "critical_journeys_not_tested": journeys_not_tested,
        "total_open_defects": total_open_defects,
        "governance_status": governance_status,
        "governance_gates": governance_gates,
        "missing_evidence": missing_evidence,
        "findings": findings,
    }