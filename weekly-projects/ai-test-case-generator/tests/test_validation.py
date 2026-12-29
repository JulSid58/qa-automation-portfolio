import pytest

from ai_test_case_generator.generator import validate_test_cases


VALID_CASE = {
    "title": "Sign in with valid credentials",
    "type": "positive",
    "preconditions": "",
    "steps": ["Enter valid credentials.", "Click Sign in."],
    "expected_result": "The user is signed in.",
    "priority": "high",
}


def test_validate_test_cases_accepts_valid_payload():
    assert validate_test_cases({"test_cases": [VALID_CASE]}) == [VALID_CASE]


def test_validate_test_cases_rejects_missing_fields():
    incomplete_case = {"title": "Incomplete case"}

    with pytest.raises(ValueError, match="missing fields"):
        validate_test_cases({"test_cases": [incomplete_case]})


def test_validate_test_cases_rejects_duplicate_titles():
    duplicate = {**VALID_CASE, "title": VALID_CASE["title"].upper()}

    with pytest.raises(ValueError, match="Duplicate test case title"):
        validate_test_cases({"test_cases": [VALID_CASE, duplicate]})


def test_validate_test_cases_rejects_unknown_priority():
    invalid_case = {**VALID_CASE, "priority": "critical"}

    with pytest.raises(ValueError, match="unsupported priority"):
        validate_test_cases({"test_cases": [invalid_case]})
