# Enterprise Integration Reliability Patterns

> **NOT APPROVED FOR PUBLIC RELEASE — local review candidate using fictional data.**

A runnable, vendor-neutral reference for failure-aware message integration. It demonstrates canonical envelopes, explicit schema compatibility, idempotent consumption, retry classification, dead-letter replay, item-level partial failure, and reconciliation.

## Why it exists

Delivery guarantees alone do not guarantee a business effect happens exactly once. The reference makes the control points visible and testable without claiming production performance or operational outcomes.

## Quick start

```bash
uv sync --extra dev
uv run pytest -q
uv run ruff check .
uv run mypy
uv run integration-quality --messages examples/messages.jsonl --schemas examples/schemas.json --expected examples/expected_ids.txt --output outputs/report.json
```

The example intentionally produces one processed message, one duplicate, and one dead-letter for an unsupported version. See `docs/architecture.md` and the canonical JSON Schema.

## Acceptance criteria

- Duplicate message IDs cannot repeat the effect.
- Unsupported schemas enter a replayable dead-letter store.
- Retry classes separate throttling, transient failures, and permanent failures.
- Partial batches preserve per-item status.
- Reconciliation reports missing and unexpected committed IDs.

All fixtures are synthetic. This is an educational reference, not a production service or benchmark.
