import json
from types import SimpleNamespace

import pytest

from ai_test_case_generator.generator import generate_test_cases


VALID_CASE = {
    "title": "Sign in with valid credentials",
    "type": "positive",
    "preconditions": "A registered user account exists.",
    "steps": ["Open the sign-in page.", "Enter valid credentials.", "Click Sign in."],
    "expected_result": "The user is signed in.",
    "priority": "high",
}


class FakeCompletions:
    def __init__(self, content: str):
        self.content = content
        self.request = None

    def create(self, **kwargs):
        self.request = kwargs
        message = SimpleNamespace(content=self.content)
        choice = SimpleNamespace(message=message)
        return SimpleNamespace(choices=[choice])


class FakeClient:
    def __init__(self, content: str):
        self.completions = FakeCompletions(content)
        self.chat = SimpleNamespace(completions=self.completions)


def test_generate_test_cases_returns_validated_cases():
    client = FakeClient(json.dumps({"test_cases": [VALID_CASE]}))

    result = generate_test_cases("Users can sign in.", client=client, model="test-model")

    assert result == [VALID_CASE]
    assert client.completions.request["model"] == "test-model"
    assert client.completions.request["response_format"] == {"type": "json_object"}


def test_generate_test_cases_rejects_invalid_json():
    client = FakeClient("not json")

    with pytest.raises(ValueError, match="not valid JSON"):
        generate_test_cases("Users can sign in.", client=client)


def test_generate_test_cases_rejects_empty_requirement():
    client = FakeClient(json.dumps({"test_cases": [VALID_CASE]}))

    with pytest.raises(ValueError, match="must not be empty"):
        generate_test_cases("   ", client=client)
