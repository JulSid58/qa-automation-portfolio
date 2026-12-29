import argparse
import json
from pathlib import Path

from ai_test_case_generator.generator import generate_test_cases


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate QA test cases from a requirement text file using AI."
    )
    parser.add_argument("requirement_file", type=Path, help="Path to a text file with a requirement.")
    args = parser.parse_args()

    requirement = args.requirement_file.read_text(encoding="utf-8")
    test_cases = generate_test_cases(requirement)

    print(json.dumps({"test_cases": test_cases}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
