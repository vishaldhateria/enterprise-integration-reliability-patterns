from pathlib import Path

from integration_reliability.cli import run


def test_cli_writes_auditable_report(tmp_path: Path) -> None:
    report = run(
        Path("examples/messages.jsonl"),
        Path("examples/schemas.json"),
        Path("examples/expected_ids.txt"),
        tmp_path / "report.json",
    )
    assert [item["status"] for item in report["outcomes"]] == [
        "processed",
        "duplicate",
        "dead_lettered",
    ]
    assert report["reconciliation"]["missing"] == ()
    assert (tmp_path / "report.json").exists()
