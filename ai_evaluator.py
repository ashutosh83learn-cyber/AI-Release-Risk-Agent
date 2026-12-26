import re


def evaluate_ai_response(metrics: dict, ai_response: str) -> dict:
    """
    Perform initial rule-based validation of AI-generated
    release risk analysis.

    This evaluator detects selected known problems.
    It does not guarantee factual accuracy.
    """

    issues = []

    # CHECK 1: Empty AI response
    if not ai_response or not ai_response.strip():
        issues.append(
            "AI response is empty."
        )

        return {
            "validation_status": "FAILED",
            "validation_findings": issues
        }

    response = ai_response.lower()

    # CHECK 2: Test pass rate confused with test coverage
    coverage_confusion_patterns = [
        r"\d+(?:\.\d+)?%\s+of\s+(?:the\s+)?software\s+is\s+not\s+(?:fully\s+)?tested",
        r"\d+(?:\.\d+)?%\s+of\s+(?:the\s+)?software\s+is\s+untested",
        r"\d+(?:\.\d+)?%\s+test\s+coverage\s+gap",
    ]

    for pattern in coverage_confusion_patterns:
        if re.search(pattern, response):
            issues.append(
                "Possible confusion between test pass rate "
                "and software test coverage."
            )
            break

    # CHECK 3: Unsupported universal automation targets
    automation_patterns = [
        r"100%\s+automation",
        r"100%\s+automated",
        r"automate\s+100%",
        r"automation\s+coverage\s+to\s+100%",
    ]

    for pattern in automation_patterns:
        if re.search(pattern, response):
            issues.append(
                "AI recommends a universal 100% automation "
                "target without supporting evidence."
            )
            break

    # CHECK 4: Unsupported confirmed security incidents
    security_patterns = [
        r"security\s+breach\s+occurred",
        r"data\s+breach\s+occurred",
        r"confirmed\s+security\s+breach",
    ]

    for pattern in security_patterns:
        if re.search(pattern, response):
            issues.append(
                "AI may be presenting an unsupported "
                "security incident as a confirmed fact."
            )
            break

    # CHECK 5: Required report sections
    required_sections = [
        "executive summary",
        "quality concerns",
        "business impact",
        "mitigation",
    ]

    for section in required_sections:
        if section not in response:
            issues.append(
                f"Missing expected report section: {section}"
            )

    # CHECK 6: Basic completeness
    if len(ai_response.strip()) < 100:
        issues.append(
            "AI response appears too short for the "
            "requested executive assessment."
        )

    # Final validation result
    if issues:
        status = "FLAGGED_FOR_REVIEW"
    else:
        status = "NO_RULE_VIOLATIONS_DETECTED"

    return {
        "validation_status": status,
        "validation_findings": issues
    }


# Test evaluator independently
if __name__ == "__main__":

    sample_metrics = {
        "test_pass_rate": 85,
        "critical_defects": 2,
        "high_defects": 8,
        "automation_coverage": 65,
        "production_incidents": 4
    }

    sample_ai_response = """
    Executive Summary:
    The release has quality concerns requiring investigation.

    Quality Concerns:
    15% of the software is not tested.
    Two critical defects remain open.

    Business Impact:
    Customer-facing functionality may be affected.

    Mitigation:
    Review unresolved defects and investigate failed tests.
    """

    result = evaluate_ai_response(
        sample_metrics,
        sample_ai_response
    )

    print("\nAI QUALITY GATE RESULTS")
    print("-----------------------")

    print("Validation Status:", result["validation_status"])

    print("\nValidation Findings:")

    for issue in result["validation_findings"]:
        print("-", issue)