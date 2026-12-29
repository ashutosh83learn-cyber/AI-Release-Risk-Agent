from risk_engine_v2 import calculate_release_risk_v2
import pytest


def test_release_with_governance_escalation():

    metrics = {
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
        "high_production_incidents": 2,
    }

    result = calculate_release_risk_v2(metrics)

    assert result["governance_status"] == "ESCALATION_REQUIRED"
    assert result["critical_journeys_not_tested"] == 1
    assert result["total_open_defects"] == 45
    assert len(result["governance_gates"]) == 3

    import pytest


def valid_metrics():
    return {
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
        "high_production_incidents": 2,
    }


def test_invalid_test_execution_total():
    metrics = valid_metrics()
    metrics["passed_tests"] = 800

    with pytest.raises(ValueError):
        calculate_release_risk_v2(metrics)


def test_requirements_coverage_exceeds_total():
    metrics = valid_metrics()
    metrics["requirements_covered"] = 120

    with pytest.raises(ValueError):
        calculate_release_risk_v2(metrics)


def test_invalid_critical_journey_counts():
    metrics = valid_metrics()
    metrics["critical_journeys_passed"] = 9
    metrics["critical_journeys_failed"] = 3

    with pytest.raises(ValueError):
        calculate_release_risk_v2(metrics)


def test_release_blockers_exceed_open_defects():
    metrics = valid_metrics()
    metrics["release_blocking_defects"] = 50

    with pytest.raises(ValueError):
        calculate_release_risk_v2(metrics)


def test_invalid_production_incident_counts():
    metrics = valid_metrics()
    metrics["critical_production_incidents"] = 3
    metrics["high_production_incidents"] = 3

    with pytest.raises(ValueError):
        calculate_release_risk_v2(metrics)


def test_negative_defect_count():
    metrics = valid_metrics()
    metrics["critical_defects"] = -1

    with pytest.raises(ValueError):
        calculate_release_risk_v2(metrics)


def test_missing_required_field():
    metrics = valid_metrics()
    del metrics["total_planned_tests"]

    with pytest.raises(ValueError):
        calculate_release_risk_v2(metrics)


def test_no_mandatory_gates_triggered():
    metrics = valid_metrics()

    metrics["release_blocking_defects"] = 0
    metrics["critical_journeys_passed"] = 10
    metrics["critical_journeys_failed"] = 0

    result = calculate_release_risk_v2(metrics)

    assert result["governance_status"] == (
        "NO_MANDATORY_GATES_TRIGGERED"
    )
    assert result["governance_gates"] == []


def test_missing_evidence():
    metrics = valid_metrics()

    metrics["total_requirements"] = 0
    metrics["requirements_covered"] = 0

    result = calculate_release_risk_v2(metrics)

    assert result["governance_status"] == "INCOMPLETE_EVIDENCE"
    assert "Requirements scope is missing." in result["missing_evidence"]
