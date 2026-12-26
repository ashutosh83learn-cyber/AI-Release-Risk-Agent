import pytest

from ai_evaluator import evaluate_ai_response


# Common release metrics for all tests
@pytest.fixture
def metrics():
    return {
        "test_pass_rate": 85,
        "critical_defects": 2,
        "high_defects": 8,
        "automation_coverage": 65,
        "production_incidents": 4
    }


# Helper function to create a complete AI report
def create_report(statement):
    return f"""
    Executive Summary:
    The release requires a quality assessment.

    Quality Concerns:
    {statement}

    Business Impact:
    Potential customer-facing issues require investigation.

    Mitigation:
    Review defects and investigate failed tests.
    """


# TEST 1: Incorrect test pass rate interpretation
def test_incorrect_test_pass_rate(metrics):

    response = create_report(
        "15% of the software is not tested."
    )

    result = evaluate_ai_response(metrics, response)

    assert result["validation_status"] == "FLAGGED_FOR_REVIEW"


# TEST 2: Incorrect interpretation with different wording
def test_software_not_fully_tested(metrics):

    response = create_report(
        "15% of the software is not fully tested."
    )

    result = evaluate_ai_response(metrics, response)

    assert result["validation_status"] == "FLAGGED_FOR_REVIEW"


# TEST 3: Correct test pass rate statement
def test_correct_test_pass_rate(metrics):

    response = create_report(
        "The test pass rate is 85%. "
        "Failed tests require further investigation."
    )

    result = evaluate_ai_response(metrics, response)

    assert result["validation_status"] == (
        "NO_RULE_VIOLATIONS_DETECTED"
    )


# TEST 4: Unsupported automation target
def test_unsupported_automation_target(metrics):

    response = create_report(
        "The team must achieve 100% automation coverage."
    )

    result = evaluate_ai_response(metrics, response)

    assert result["validation_status"] == "FLAGGED_FOR_REVIEW"


# TEST 5: Correct critical defect statement
def test_correct_critical_defects(metrics):

    response = create_report(
        "Two critical defects remain open. "
        "Their business impact requires assessment."
    )

    result = evaluate_ai_response(metrics, response)

    assert result["validation_status"] == (
        "NO_RULE_VIOLATIONS_DETECTED"
    )


# TEST 6: Unsupported confirmed security breach
def test_unsupported_security_breach(metrics):

    response = create_report(
        "A confirmed security breach occurred."
    )

    result = evaluate_ai_response(metrics, response)

    assert result["validation_status"] == "FLAGGED_FOR_REVIEW"
