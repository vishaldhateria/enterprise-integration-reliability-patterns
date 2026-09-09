# Reliability architecture

A canonical envelope isolates transport concerns from business payloads. Consumers validate the message type and schema version before effects occur, commit an idempotency key with the effect, and route unsupported messages to a dead-letter store. Retry policy distinguishes transient service failures, throttling, and permanent input failures. Batch processing records each item independently; reconciliation compares expected business identifiers with committed identifiers. Replay uses the original immutable envelope and passes through the same validation and deduplication path.

## Failure boundaries

- **Before commit:** retry transient failures with bounded exponential delay and jitter.
- **Ambiguous commit:** query the idempotency store before retrying.
- **Permanent contract error:** dead-letter with reason and immutable source context.
- **Partial batch failure:** acknowledge successful items and retain failed item identities.
- **Drift:** reconcile source expectations against committed effects on a schedule.
