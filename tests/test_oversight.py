"""P6: the audit trail's tamper evidence and the oversight gate. No model call."""
import json

import pytest

from triage.audit import GENESIS, AuditLog, sha256_text
from triage.oversight import Oversight, OversightError
from triage.oversight_cli import main as cli_main

DESCRIPTION = "We use a CV screening tool that ranks job applicants automatically for our recruiters."


def state_for(status: str, answer: str = "ANSWER TEXT", tier: str = "high") -> dict:
    return {"status": status, "tier": tier, "confidence": 0.9, "borderline": False, "answer": answer, "retrieved": ["ai-act/anx-III#2"],
            "reasons": ["classifier flagged the case as borderline"] if status == "escalated" else [],
            "guard": [{"field": "rationale", "why": ["x"]}], "verified": [{"chunk_id": "ai-act/art-9#1", "quote": "q", "text": "model prose"}],
            "rejected": [], "rationale": "model prose that must not be stored"}


@pytest.fixture
def gate(tmp_path):
    return Oversight(AuditLog(tmp_path / "audit.jsonl"))


def submit(gate, case_id, status, answer="ANSWER TEXT"):
    return gate.submit(state_for(status, answer), DESCRIPTION, corpus_sha256="c" * 64, model="haiku", code_version="abc123", case_id=case_id)


# ---- the chain ---------------------------------------------------------------------------------------

def test_an_untouched_chain_verifies(gate):
    submit(gate, "c1", "answered")
    submit(gate, "c2", "escalated")
    assert gate.log.verify() == []
    assert gate.log.records()[0]["prev"] == GENESIS


def test_editing_a_record_is_detected(gate, tmp_path):
    submit(gate, "c1", "escalated")
    submit(gate, "c2", "answered")
    path = tmp_path / "audit.jsonl"
    path.write_text(path.read_text().replace('"status":"escalated"', '"status":"answered"').replace('"status": "escalated"', '"status": "answered"'))
    assert any("edited" in problem for problem in gate.log.verify())


def test_removing_a_middle_record_is_detected(gate, tmp_path):
    for case in ("c1", "c2", "c3"):
        submit(gate, case, "answered")
    path = tmp_path / "audit.jsonl"
    lines = path.read_text().splitlines()
    path.write_text("\n".join([lines[0], lines[2]]) + "\n")
    assert gate.log.verify()


def test_reordering_records_is_detected(gate, tmp_path):
    for case in ("c1", "c2", "c3"):
        submit(gate, case, "answered")
    path = tmp_path / "audit.jsonl"
    lines = path.read_text().splitlines()
    path.write_text("\n".join([lines[1], lines[0], lines[2]]) + "\n")
    assert gate.log.verify()


def test_a_cut_off_tail_is_only_detected_against_an_anchored_head(gate, tmp_path):
    """The documented limit: truncation leaves a valid chain. An externally stored head catches it."""
    for case in ("c1", "c2", "c3"):
        submit(gate, case, "answered")
    anchored = gate.log.head()
    path = tmp_path / "audit.jsonl"
    path.write_text("\n".join(path.read_text().splitlines()[:2]) + "\n")
    assert gate.log.verify() == []
    assert gate.log.verify(expected_head=anchored)


def test_the_description_and_model_prose_are_never_written(gate, tmp_path):
    submit(gate, "c1", "answered")
    raw = (tmp_path / "audit.jsonl").read_text()
    assert "CV screening" not in raw and "model prose" not in raw
    record = gate.log.records()[0]
    assert record["description_sha256"] == sha256_text(DESCRIPTION) and record["description_chars"] == len(DESCRIPTION)
    assert record["cited_chunks"] == ["ai-act/art-9#1"] and record["guard_fields"] == ["rationale"]


# ---- the gate ----------------------------------------------------------------------------------------

def test_an_answered_case_releases_at_once_and_is_logged(gate):
    submit(gate, "c1", "answered")
    assert gate.release("c1", "ANSWER TEXT") == "ANSWER TEXT"
    assert gate.log.records()[-1]["event"] == "release" and gate.log.records()[-1]["reviewed"] is False


def test_an_escalated_case_cannot_be_released_without_a_decision(gate):
    submit(gate, "c1", "escalated")
    with pytest.raises(OversightError, match="no recorded human decision"):
        gate.release("c1", "ANSWER TEXT")
    assert gate.pending() == ["c1"]
    assert [record["event"] for record in gate.log.records()] == ["triage"]       # a refused release writes nothing


def test_a_confirmed_case_releases_with_the_reviewer_named(gate):
    submit(gate, "c1", "escalated")
    gate.review("c1", "Ana Sousa", "confirm", "Annex III 4(a) applies; tier stands.")
    out = gate.release("c1", "ANSWER TEXT")
    assert out.startswith("ANSWER TEXT") and "confirm by Ana Sousa" in out and "final tier high" in out
    assert gate.pending() == []


def test_a_changed_tier_is_recorded_beside_the_proposed_one(gate):
    submit(gate, "c1", "escalated")
    record = gate.review("c1", "Ana Sousa", "change_tier", "Art 6(3)(b) derogation applies.", final_tier="minimal")
    assert record["proposed_tier"] == "high" and record["final_tier"] == "minimal"
    assert "final tier minimal" in gate.release("c1", "ANSWER TEXT")


def test_a_rejected_case_is_never_released(gate):
    submit(gate, "c1", "escalated")
    gate.review("c1", "Ana Sousa", "reject", "Description too vague to rely on.")
    with pytest.raises(OversightError, match="rejected"):
        gate.release("c1", "ANSWER TEXT")


def test_a_refused_case_is_never_released_and_cannot_be_reviewed(gate):
    submit(gate, "c1", "refused")
    with pytest.raises(OversightError, match="refused"):
        gate.release("c1", "ANSWER TEXT")
    with pytest.raises(OversightError, match="only escalated"):
        gate.review("c1", "Ana Sousa", "confirm", "n/a")


def test_text_changed_after_triage_is_not_released(gate):
    submit(gate, "c1", "answered")
    with pytest.raises(OversightError, match="does not match the audited answer"):
        gate.release("c1", "ANSWER TEXT, edited")


@pytest.mark.parametrize("kwargs, message", [
    ({"reviewer": " ", "decision": "confirm", "note": "ok"}, "reviewer name"),
    ({"reviewer": "Ana", "decision": "confirm", "note": " "}, "written reason"),
    ({"reviewer": "Ana", "decision": "approve", "note": "ok"}, "decision must be"),
    ({"reviewer": "Ana", "decision": "change_tier", "note": "ok"}, "final_tier is required"),
    ({"reviewer": "Ana", "decision": "confirm", "note": "ok", "final_tier": "high"}, "final_tier is required"),
    ({"reviewer": "Ana", "decision": "change_tier", "note": "ok", "final_tier": "undetermined"}, "final_tier must be"),
])
def test_a_review_needs_a_name_a_reason_and_a_valid_decision(gate, kwargs, message):
    submit(gate, "c1", "escalated")
    with pytest.raises(OversightError, match=message):
        gate.review("c1", **kwargs)


def test_a_case_gets_one_decision_only(gate):
    submit(gate, "c1", "escalated")
    gate.review("c1", "Ana", "confirm", "ok")
    with pytest.raises(OversightError, match="already has"):
        gate.review("c1", "Ana", "reject", "changed my mind")


def test_an_unknown_case_is_refused(gate):
    with pytest.raises(OversightError, match="unknown case"):
        gate.release("nope", "x")


def test_the_cli_walks_the_gate_end_to_end(gate, tmp_path, capsys):
    submit(gate, "c1", "escalated")
    trace = tmp_path / "trace.json"
    trace.write_text(json.dumps({"answer": "ANSWER TEXT"}))
    audit = str(tmp_path / "audit.jsonl")
    assert cli_main(["--audit", audit, "release", "c1", "--trace", str(trace)]) == 2
    assert cli_main(["--audit", audit, "review", "c1", "--reviewer", "Ana", "--decision", "confirm", "--note", "ok"]) == 0
    assert cli_main(["--audit", audit, "release", "c1", "--trace", str(trace)]) == 0
    assert cli_main(["--audit", audit, "verify"]) == 0
    assert "chain intact" in capsys.readouterr().out
