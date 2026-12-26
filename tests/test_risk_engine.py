import pytest

from risk_engine import calculate_release_risk


def test_high_risk_release():
    metrics = {
        "test_pass_rate": 85,
        "critical_defects": 2,
        "high_defects": 8,
        "automation_coverage": 65,
        "production_incidents": 4,
    }

    result = calculate_release_risk(metrics)

    assert result["risk_score"] == 90
    assert result["risk_level"] == "HIGH"
    assert len(result["findings"]) == 5


def test_low_risk_release():
    metrics = {
        "test_pass_rate": 98,
        "critical_defects": 0,
        "high_defects": 1,
        "automation_coverage": 90,
        "production_incidents": 0,
    }

    result = calculate_release_risk(metrics)

    assert result["risk_score"] == 2
    assert result["risk_level"] == "LOW"
    assert len(result["findings"]) == 0


def test_current_rules_classify_score_35_as_low():
    metrics = {
        "test_pass_rate": 85,
        "critical_defects": 0,
        "high_defects": 8,
        "automation_coverage": 85,
        "production_incidents": 0,
    }

    result = calculate_release_risk(metrics)

    assert result["risk_score"] == 35
    assert result["risk_level"] == "LOW"


def test_missing_metric():
    metrics = {
        "test_pass_rate": 95,
        "critical_defects": 0,
    }

    with pytest.raises(ValueError):
        calculate_release_risk(metrics)