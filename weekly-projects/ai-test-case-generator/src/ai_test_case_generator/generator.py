import json
import os
from typing import Any

from openai import OpenAI


SYSTEM_PROMPT = """You are an experienced QA engineer.
Analyze the supplied product requirement and suggest clear, testable test cases.
Cover positive, negative, and boundary scenarios when they are relevant.
Do not invent product behavior that is not supported by the requirement.
If an expected result is not specified, phrase it cautiously and flag the uncertainty
in the expected_result instead of presenting an assumption as a confirmed fact.
Return only a JSON object with a top-level "test_cases" array.
Each test case must contain:
- title: concise test case title
- type: one of "positive", "negative", "boundary"
- preconditions: string (use an empty string if none are stated)
- steps: array of strings
- expected_result: string
- priority: one of "high", "medium", "low"
"""


ALLOWED_TYPES = {"positive", "negative", "boundary"}
ALLOWED_PRIORITIES = {"high", "medium", "low"}
REQUIRED_FIELDS = {
    "title",
    "type",
    "preconditions",
    "steps",
    "expected_result",
    "priority",
}


def validate_test_cases(payload: dict[str, Any]) -> list[dict[str, Any]]:
    """Validate the structure and required values returned by the model."""
    if not isinstance(payload, dict) or not isinstance(payload.get("test_cases"), list):
        raise ValueError('The response must contain a "test_cases" array.')

    test_cases = payload["test_cases"]
    if not test_cases:
        raise ValueError("The response contains no test cases.")

    seen_titles: set[str] = set()

    for index, test_case in enumerate(test_cases, start=1):
        if not isinstance(test_case, dict):
            raise ValueError(f"Test case {index} must be a JSON object.")

        missing_fields = REQUIRED_FIELDS - test_case.keys()
        if missing_fields:
            missing = ", ".join(sorted(missing_fields))
            raise ValueError(f"Test case {index} is missing fields: {missing}.")

        for field in ("title", "preconditions", "expected_result"):
            if not isinstance(test_case[field], str) or not test_case[field].strip():
                if field == "preconditions" and test_case[field] == "":
                    continue
                raise ValueError(f'Test case {index} has an invalid "{field}" value.')

        if test_case["type"] not in ALLOWED_TYPES:
            raise ValueError(f'Test case {index} has an unsupported type.')

        if test_case["priority"] not in ALLOWED_PRIORITIES:
            raise ValueError(f'Test case {index} has an unsupported priority.')

        if (
            not isinstance(test_case["steps"], list)
            or not test_case["steps"]
            or any(not isinstance(step, str) or not step.strip() for step in test_case["steps"])
        ):
            raise ValueError(f'Test case {index} must contain a non-empty list of steps.')

        normalized_title = test_case["title"].strip().casefold()
        if normalized_title in seen_titles:
            raise ValueError(f'Duplicate test case title: "{test_case["title"]}".')
        seen_titles.add(normalized_title)

    return test_cases


def generate_test_cases(
    requirement: str,
    client: Any | None = None,
    model: str | None = None,
) -> list[dict[str, Any]]:
    """Generate and validate test cases for a product requirement."""
    if not requirement or not requirement.strip():
        raise ValueError("Requirement must not be empty.")

    api_client = client or OpenAI()
    selected_model = model or os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    response = api_client.chat.completions.create(
        model=selected_model,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": requirement.strip()},
        ],
    )

    content = response.choices[0].message.content
    if not content:
        raise ValueError("The model returned an empty response.")

    try:
        payload = json.loads(content)
    except json.JSONDecodeError as error:
        raise ValueError("The model response is not valid JSON.") from error

    return validate_test_cases(payload)
