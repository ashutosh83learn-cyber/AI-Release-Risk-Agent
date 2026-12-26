def calculate_release_risk(metrics):
    """
    Calculate release risk based on quality metrics.

    Score ranges from 0 (lowest risk) to 100 (highest risk).
    """

    required_fields = [
        "test_pass_rate",
        "critical_defects",
        "high_defects",
        "automation_coverage",
        "production_incidents",
    ]

    for field in required_fields:
        if field not in metrics:
            raise ValueError(f"Missing required metric: {field}")

    for field in ["test_pass_rate", "automation_coverage"]:
        value = metrics[field]
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            raise ValueError(f"{field} must be numeric")
        if not 0 <= value <= 100:
            raise ValueError(f"{field} must be between 0 and 100")

    for field in ["critical_defects", "high_defects", "production_incidents"]:
        value = metrics[field]
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError(f"{field} must be a non-negative integer")

    risk_score = 0
    findings = []

    # Test execution risk
    test_pass_rate = metrics["test_pass_rate"]

    test_execution_risk = round(100 - test_pass_rate)

    risk_score += test_execution_risk

    if test_pass_rate < 70:
        findings.append(
            "Critical concern: Test pass rate below 70%"
        )

    elif test_pass_rate < 90:
        findings.append(
            "High concern: Test pass rate below 90%"
        )

    elif test_pass_rate < 95:
        findings.append(
            "Moderate concern: Test pass rate below 95%"
        )

    # Critical defects
    if metrics["critical_defects"] > 0:
        risk_score += 30
        findings.append("Critical defects remain open")

    # High-severity defects
    if metrics["high_defects"] > 5:
        risk_score += 20
        findings.append("More than 5 high-severity defects remain open")

    # Automation coverage
    if metrics["automation_coverage"] < 70:
        risk_score += 15
        findings.append("Automation coverage below 70%")

    # Production incidents
    if metrics["production_incidents"] > 3:
        risk_score += 10
        findings.append("More than 3 recent production incidents")

    risk_score = min(risk_score, 100)

    if risk_score >= 70:
        risk_level = "HIGH"
    elif risk_score >= 40:
        risk_level = "MEDIUM"
    else:
        risk_level = "LOW"

    return {
        "risk_score": risk_score,
        "risk_level": risk_level,
        "findings": findings,
    }


if __name__ == "__main__":
    sample_metrics = {
        "test_pass_rate": 85,
        "critical_defects": 2,
        "high_defects": 8,
        "automation_coverage": 65,
        "production_incidents": 4,
    }

    result = calculate_release_risk(sample_metrics)

    print("Release Risk Assessment")
    print("-----------------------")
    print("Risk Score:", result["risk_score"])
    print("Risk Level:", result["risk_level"])
    print("Findings:")

    for finding in result["findings"]:
        print("-", finding)