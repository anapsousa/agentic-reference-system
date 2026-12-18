"""Audit trail (P6, ADR 0011): an append-only, hash-chained JSONL log of what the triage agent did and
which human decided what.

Each record carries the sha256 of the previous record, so editing, removing or reordering any record
breaks the chain and `verify` names the first broken position. Standard library only.

What it does NOT do (see ADR 0011): it cannot detect that the last records were cut off (store `head()`
somewhere else to anchor the end), it is not access-controlled, and the reviewer name is a claim, not an
authenticated identity.

Data minimisation: the description a user typed is never written, only its sha256 and length. A reviewer
who needs the text must get it from the caller, who already holds it."""
from __future__ import annotations

import hashlib
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

GENESIS = "0" * 64


def _digest(record: dict) -> str:
    """Hash of the record without its own `hash` field, with stable key order."""
    body = {key: value for key, value in record.items() if key != "hash"}
    return hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


class AuditLog:
    def __init__(self, path: Path | str):
        self.path = Path(path)

    def records(self) -> list[dict]:
        if not self.path.exists():
            return []
        return [json.loads(line) for line in self.path.read_text().splitlines() if line.strip()]

    def head(self) -> str:
        """Hash of the newest record. Keep a copy outside this file to detect a truncated tail."""
        records = self.records()
        return records[-1]["hash"] if records else GENESIS

    def append(self, event: str, **fields) -> dict:
        records = self.records()
        record = {"seq": len(records), "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"), "event": event,
                  "prev": records[-1]["hash"] if records else GENESIS, **fields}
        record["hash"] = _digest(record)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a") as handle:                       # append only: nothing here rewrites an earlier line
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
        return record

    def verify(self, expected_head: str | None = None) -> list[str]:
        """Return the problems found, empty when the chain is intact. `expected_head` also catches a cut-off tail."""
        problems: list[str] = []
        previous = GENESIS
        records = self.records()
        for position, record in enumerate(records):
            if record.get("seq") != position:
                problems.append(f"record {position}: seq is {record.get('seq')} (a record was removed or reordered)")
            if record.get("prev") != previous:
                problems.append(f"record {position}: prev does not match the hash of the record before it")
            if record.get("hash") != _digest(record):
                problems.append(f"record {position}: content does not match its hash (edited)")
            previous = record.get("hash", "")
        if expected_head is not None and (records[-1]["hash"] if records else GENESIS) != expected_head:
            problems.append("head does not match the anchored head (records were added after, or cut off from, the anchor)")
        return problems


def new_case_id() -> str:
    return uuid.uuid4().hex[:12]


def triage_fields(state: dict, description: str, *, corpus_sha256: str, model: str, code_version: str, case_id: str) -> dict:
    """The facts of one triage, without the description text and without any model prose.

    Model prose (rationale, obligation text) is deliberately not stored: it is what the output guard
    (ADR 0009) treats as untrusted. The citations are stored as chunk ids, which are checkable against the corpus."""
    return {
        "case_id": case_id,
        "description_sha256": sha256_text(description),
        "description_chars": len(description),
        "model": model,
        "code_version": code_version,
        "corpus_sha256": corpus_sha256,
        "retrieved": state.get("retrieved", []),
        "tier": state.get("tier"),
        "confidence": state.get("confidence"),
        "borderline": state.get("borderline"),
        "status": state.get("status"),
        "reasons": state.get("reasons", []),
        "guard_fields": sorted({guard["field"] for guard in state.get("guard", [])}),
        "cited_chunks": sorted({item["chunk_id"] for item in state.get("verified", [])}),
        "obligations_verified": len(state.get("verified", [])),
        "obligations_rejected": len(state.get("rejected", [])),
        "answer_sha256": sha256_text(state.get("answer", "")),
    }
