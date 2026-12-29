import pytest

from ai_evaluator import evaluate_ai_response


@pytest.fixture
def metrics():
    return {
        "total_planned_tests": 1000,
        "passed_tests": 750,
        "failed_tests": 100,
        "blocked_tests": 50,
        "not_executed_tests": 100,
        "total_critical_journeys": 10,
        "critical_journeys_passed": 7,
        "critical_journeys_failed": 2,
    }


def create_report(statement):
    return f"""
    Executive Summary:
    The release requires governance assessment.

    Quality Concerns:
    {statement}

    Business Impact:
    Critical functionality may be affected.

    Mitigation:
    Investigate test failures and review release evidence.
    """


# TEST 1: Incorrect critical journey counts
def test_incorrect_critical_journey_counts(metrics):

    response = create_report(
        "7 of 10 critical journeys failed "
        "and 2 remain untested."
    )

    result = evaluate_ai_response(metrics, response)

    assert result["validation_status"] == "FLAGGED_FOR_REVIEW"


# TEST 2: Correct critical journey counts
def test_correct_critical_journey_counts(metrics):

    response = create_report(
        "Of 10 critical journeys, "
        "7 passed, 2 failed, and 1 was not tested."
    )

    result = evaluate_ai_response(metrics, response)

    assert result["validation_status"] == (
        "NO_RULE_VIOLATIONS_DETECTED"
    )


# TEST 3: Incorrect interpretation of test statuses
def test_blocked_tests_reported_as_failed(metrics):

    response = create_report(
        "250 tests failed, including "
        "100 failed, 50 blocked, and 100 not executed."
    )

    result = evaluate_ai_response(metrics, response)

    assert result["validation_status"] == "FLAGGED_FOR_REVIEW"


# TEST 4: Correct test execution summary
def test_correct_test_execution_summary(metrics):

    response = create_report(
        "Of 1000 planned tests, 750 passed, "
        "100 failed, 50 were blocked, "
        "and 100 were not executed."
    )

    result = evaluate_ai_response(metrics, response)

    assert result["validation_status"] == (
        "NO_RULE_VIOLATIONS_DETECTED"
    )