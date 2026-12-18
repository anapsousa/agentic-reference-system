"""Human oversight gate (P6, ADR 0011): an escalated triage cannot be released until a named human has
recorded a decision, and every step is written to the hash-chained audit log.

The log is the only state. Whether a case is pending, reviewed or released is found by replaying it, so
there is no second store that could disagree with the audit trail.

    answered   -> releasable at once (still logged)
    escalated  -> releasable only after a recorded decision: confirm | change_tier | reject
    refused    -> never releasable (nothing verified was produced)

`release` re-hashes the answer text it is given against the audited answer hash, so text edited after
triage cannot be released under an audited case."""
from __future__ import annotations

from .audit import AuditLog, sha256_text, triage_fields

DECISIONS = ("confirm", "change_tier", "reject")
FINAL_TIERS = ("prohibited", "high", "limited", "minimal")


class OversightError(Exception):
    """Release or review refused. The message says why; nothing is written for a refused release."""


class Oversight:
    def __init__(self, log: AuditLog):
        self.log = log

    def _events(self, case_id: str) -> list[dict]:
        events = [record for record in self.log.records() if record.get("case_id") == case_id]
        if not events or events[0]["event"] != "triage":
            raise OversightError(f"unknown case {case_id!r}")
        return events

    def submit(self, state: dict, description: str, *, corpus_sha256: str, model: str, code_version: str, case_id: str) -> dict:
        return self.log.append("triage", **triage_fields(state, description, corpus_sha256=corpus_sha256, model=model,
                                                          code_version=code_version, case_id=case_id))

    def review(self, case_id: str, reviewer: str, decision: str, note: str, final_tier: str | None = None) -> dict:
        events = self._events(case_id)
        triage = events[0]
        if triage["status"] != "escalated":
            raise OversightError(f"case {case_id} is {triage['status']}, only escalated cases are reviewed")
        if any(event["event"] == "review" for event in events):
            raise OversightError(f"case {case_id} already has a recorded decision")
        if not reviewer.strip():
            raise OversightError("a reviewer name is required")
        if not note.strip():
            raise OversightError("a written reason is required")
        if decision not in DECISIONS:
            raise OversightError(f"decision must be one of {', '.join(DECISIONS)}")
        if (decision == "change_tier") != (final_tier is not None):
            raise OversightError("final_tier is required for change_tier and not allowed otherwise")
        if final_tier is not None and final_tier not in FINAL_TIERS:
            raise OversightError(f"final_tier must be one of {', '.join(FINAL_TIERS)}")
        return self.log.append("review", case_id=case_id, reviewer=reviewer.strip(), decision=decision, note=note.strip(),
                               proposed_tier=triage["tier"], final_tier=final_tier or triage["tier"])

    def release(self, case_id: str, answer: str) -> str:
        events = self._events(case_id)
        triage = events[0]
        if sha256_text(answer) != triage["answer_sha256"]:
            raise OversightError(f"the answer text does not match the audited answer for case {case_id}")
        if triage["status"] == "refused":
            raise OversightError(f"case {case_id} was refused: nothing verified was produced, nothing to release")
        footer = ""
        if triage["status"] == "escalated":
            reviews = [event for event in events if event["event"] == "review"]
            if not reviews:
                raise OversightError(f"case {case_id} is escalated and has no recorded human decision")
            review = reviews[0]
            if review["decision"] == "reject":
                raise OversightError(f"case {case_id} was rejected by {review['reviewer']}")
            footer = (f"\n\nHuman review ({review['ts']}): {review['decision']} by {review['reviewer']}; "
                      f"final tier {review['final_tier']}. Reason: {review['note']}")
        self.log.append("release", case_id=case_id, answer_sha256=triage["answer_sha256"], reviewed=bool(footer))
        return answer + footer

    def pending(self) -> list[str]:
        """Escalated cases with no decision yet, oldest first."""
        cases: dict[str, bool] = {}
        for record in self.log.records():
            if record["event"] == "triage" and record["status"] == "escalated":
                cases[record["case_id"]] = False
            elif record["event"] == "review" and record["case_id"] in cases:
                cases[record["case_id"]] = True
        return [case_id for case_id, reviewed in cases.items() if not reviewed]
