# ADR 0011: a hash-chained audit trail and a human oversight gate

Status: accepted (18 Dec 2026). Evidence: reports/p6/demo (five live triages, gate walk-through, tamper checks), tests/test_oversight.py, docs/governance/ai-act-gdpr-one-pager.md.

Context. Until P5 an escalation was only a status string. Nothing stopped an escalated draft from being copied out, nothing recorded which human looked at it, and nothing could show afterwards that a record had not been edited. The plan (P6) asks for an audit trail and an oversight gate.

Decision. Two small modules, standard library only.

**Audit trail** (`src/triage/audit.py`). Append-only JSONL. Each record holds the sha256 of the previous record, a sequence number and a UTC time. `verify` recomputes the chain and names the first problem: an edited record, a removed or reordered one. A triage record holds the case id, the sha256 and length of the description, model, code commit, corpus hash (the pin from ADR 0009), the ranked retrieval hits, tier, confidence, status, reasons, the names of the guard fields that fired, the ids of the cited chunks, the counts of verified and rejected obligations, and the sha256 of the answer.

- **Not stored:** the description text (data minimisation, GDPR Art 5(1)(c)) and any model prose. Model prose is what ADR 0009 treats as untrusted; a log is the wrong place to keep it and it is not needed to audit a decision. Chunk ids are checkable against the corpus.
- **Why not OpenTelemetry/Phoenix here.** The plan names Phoenix. Only `opentelemetry-api` is installed; the SDK, an exporter and Phoenix are new dependencies and were not approved. A JSONL chain also has a property a trace backend does not give by default: it is verifiable offline with one command. An OTel exporter can be added later as a second sink without touching this one.

**Oversight gate** (`src/triage/oversight.py`, CLI `triage.oversight_cli`). The log is the only state; case status is found by replaying it.
- `answered`: releasable, and the release is logged.
- `escalated`: `release` raises until a decision is recorded: `confirm`, `change_tier` (with a final tier) or `reject`, each with a reviewer name and a written reason. One decision per case. The released text carries a footer naming the reviewer, the decision and the final tier next to the proposed one.
- `refused`: never released and not reviewable.
- `release` re-hashes the answer text it is given against the audited answer hash, so text edited after triage is refused.
- A refused release writes nothing, so the log does not fill with attempts.

Result (live, haiku-5-5, 18 Dec). Five triages: recruitment, high, 0.92, answered; social scoring, prohibited, 0.95, answered; court anonymisation, escalated (G4 and low confidence); a thin description, escalated; the agent's own description, **undetermined, 0.20, escalated**. Release of both escalated cases was refused with exit 2 until a decision existed; an edited answer was refused; the chain verified (exit 0); editing one record and deleting one record were each detected (exit 1). 190 offline tests pass.

Eval gate. P6 changes `src/triage/` but not the graph, so the gate's "agent code changed" rule asked for a new report. Test v2, 32 cases x 3 epochs, haiku-5-5, re-run on the P6 code (reports/p6/p3-after-p6-test-v2-2026-12-18.md) against the same graph's run an hour earlier (G4, ADR 0010): tier correct 88% vs 89%, status appropriate 59% vs 59%, pass^3 on all layers 50% vs 47%, unsafe answers 6 of 96 both. That is the run-to-run noise of identical agent behaviour on this set: about 1 to 3 points on the headline numbers, and the set of cases that flip changes between runs (v01 v02 v15 v17 v21 v27 in both; others differ).

Limits (honest).
- **Tamper-evident, not tamper-proof.** Someone who can write the file can rebuild the whole chain. Cutting records off the end leaves a valid chain; `verify --head <hash>` catches it only if the head was stored somewhere the writer cannot reach (not done).
- **The reviewer is a claim.** There is no authentication, so the log shows who someone said they were. A real deployment needs identity from the surrounding system.
- **Approval fatigue is untested.** About one clear case in five escalates (ADR 0007); a reviewer who confirms by habit makes the gate decorative. No measurement of reviewer behaviour exists.
- **`--trace` files still hold the description and the model prose**, because the evaluation needs them. Only the audit path is minimised. No retention rule exists.
- The gate wraps the CLI. Nothing forces another caller of `build_graph` to use it.
- The three pending cases in `reports/p6/demo/audit.jsonl` are real and undecided; the walk-through ran on a copy with a reviewer named DEMO-REVIEWER.
