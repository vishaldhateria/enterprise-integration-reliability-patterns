from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from .core import CanonicalMessage, ReliabilityEngine


def run(
    messages_path: Path, schemas_path: Path, expected_path: Path, output_path: Path
) -> dict[str, Any]:
    raw_schemas = json.loads(schemas_path.read_text())
    engine = ReliabilityEngine({str(k): set(map(str, v)) for k, v in raw_schemas.items()})
    outcomes = []
    for line in messages_path.read_text().splitlines():
        if line.strip():
            outcomes.append(engine.process(CanonicalMessage.from_dict(json.loads(line))).__dict__)
    expected = set(expected_path.read_text().splitlines())
    reconciliation = engine.reconcile(expected)
    report = {
        "outcomes": outcomes,
        "reconciliation": {
            "missing": reconciliation.missing,
            "unexpected": reconciliation.unexpected,
        },
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2) + "\n")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Exercise integration reliability controls")
    parser.add_argument("--messages", type=Path, required=True)
    parser.add_argument("--schemas", type=Path, required=True)
    parser.add_argument("--expected", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    run(args.messages, args.schemas, args.expected, args.output)


if __name__ == "__main__":
    main()
