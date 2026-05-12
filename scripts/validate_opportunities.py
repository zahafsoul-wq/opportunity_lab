import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "validators" / "opportunity.schema.json"
PROCESSED_DIR = ROOT / "data" / "processed"
TEMPLATE_NAME = "opportunity-template.json"

WEIGHTS = {
    "pain_intensity": 0.30,
    "evidence_quality": 0.20,
    "competition_gap": 0.15,
    "open_source_adoption_potential": 0.15,
    "monetization_path": 0.10,
    "build_feasibility": 0.10,
}


def load_json(path):
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def validate_with_jsonschema(record, schema):
    try:
        from jsonschema import Draft202012Validator, FormatChecker
    except ImportError:
        return ["Install jsonschema to run schema validation: python -m pip install jsonschema"]

    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    return [
        f"{'/'.join(str(part) for part in error.absolute_path) or '<root>'}: {error.message}"
        for error in sorted(validator.iter_errors(record), key=lambda err: list(err.absolute_path))
    ]


def validate_traceability(record):
    errors = []
    evidence_urls = {item["url"] for item in record.get("evidence", []) if "url" in item}

    for index, claim in enumerate(record.get("claims", [])):
        for url in claim.get("evidence_urls", []):
            if url not in evidence_urls:
                errors.append(f"claims/{index}/evidence_urls: {url} is not present in evidence")

    return errors


def validate_score(record):
    score = record.get("score", {})
    calculated = sum(float(score.get(name, 0)) * weight for name, weight in WEIGHTS.items())
    reported = float(score.get("weighted_total", 0))

    if abs(calculated - reported) > 0.05:
        return [f"score/weighted_total: expected {calculated:.2f}, found {reported:.2f}"]

    return []


def validate_file(path, schema):
    try:
        record = load_json(path)
    except json.JSONDecodeError as error:
        return [f"{path}: invalid JSON at line {error.lineno}, column {error.colno}: {error.msg}"]

    errors = []
    errors.extend(validate_with_jsonschema(record, schema))
    errors.extend(validate_traceability(record))
    errors.extend(validate_score(record))
    return errors


def target_files(args):
    if args:
        return [Path(arg).resolve() for arg in args]

    return sorted(path for path in PROCESSED_DIR.glob("*.json") if path.name != TEMPLATE_NAME)


def main():
    schema = load_json(SCHEMA_PATH)
    files = target_files(sys.argv[1:])

    if not files:
        print("No opportunity records found. Template skipped.")
        return 0

    failures = 0
    for path in files:
        errors = validate_file(path, schema)
        if errors:
            failures += 1
            print(f"FAIL {path}")
            for error in errors:
                print(f"  - {error}")
        else:
            print(f"PASS {path}")

    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
