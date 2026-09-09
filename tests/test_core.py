def message(message_id="msg-1", version="1.0"):
    from integration_reliability.core import CanonicalMessage

    return CanonicalMessage(
        message_id,
        "order.accepted",
        version,
        "2026-01-01T00:00:00Z",
        {"order_id": "ORD-001", "amount": 12.5},
    )


def test_duplicate_is_not_processed_twice():
    from integration_reliability.core import ReliabilityEngine

    engine = ReliabilityEngine({"order.accepted": {"1.0", "1.1"}})
    assert engine.process(message()).status == "processed"
    assert engine.process(message()).status == "duplicate"


def test_unknown_schema_goes_to_dead_letter_and_can_replay():
    from integration_reliability.core import ReliabilityEngine

    engine = ReliabilityEngine({"order.accepted": {"1.0"}})
    outcome = engine.process(message(version="2.0"))
    assert outcome.status == "dead_lettered"
    engine.schemas["order.accepted"].add("2.0")
    assert engine.replay("msg-1").status == "processed"


def test_retry_classification_separates_transient_permanent_and_throttle():
    from integration_reliability.core import ReliabilityEngine, RetryClass

    engine = ReliabilityEngine({})
    assert engine.classify(503) is RetryClass.TRANSIENT
    assert engine.classify(429) is RetryClass.THROTTLED
    assert engine.classify(400) is RetryClass.PERMANENT


def test_partial_failure_and_reconciliation_are_auditable():
    from integration_reliability.core import ReliabilityEngine

    engine = ReliabilityEngine({"order.accepted": {"1.0"}})
    result = engine.process_batch([message("a"), message("b")], fail_ids={"b"})
    assert result.succeeded == ("a",)
    assert result.failed == ("b",)
    report = engine.reconcile(expected_ids={"a", "b", "c"})
    assert report.missing == ("b", "c")
    assert report.unexpected == ()
