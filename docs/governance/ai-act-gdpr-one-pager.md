# Governance one-pager: the triage agent against the EU AI Act and the GDPR

Reference system for the agentic AI principal track, P6, 18 Dec 2026. **Draft for the owner's review. Not legal advice and not reviewed by a lawyer.** Law text: Regulation (EU) 2024/1689 and Regulation (EU) 2016/679 as parsed into this repo (`data/processed/chunks.jsonl`, pinned by hash). Amendments after the retrieval date (for example digital-omnibus changes) are not tracked. Every quotation below is checked against that text by `tests/test_governance_doc.py`.

## 1. What the system is, and its risk class

An agent that reads a plain-language description of an AI system and proposes a risk tier with verified citations. It does not decide anything about a person. Its output is a draft for a human.

My reading of its own class (the author's reading, **not** the system's output and not confirmed by anyone qualified):
- **Not prohibited.** It performs no Article 5 practice.
- **Not high-risk.** It is not a safety component, and I find no Annex III area that covers compliance triage of other AI systems.
- **Article 50(1) in principle.** It interacts directly with a natural person, but the person typing a description into a command line knows it is an AI, which is the "obvious" exception in the text. Every answer also carries a disclaimer line.
- **So: minimal risk, with transparency met in practice.** It would change class if reused to screen people (employment, benefits, education), because then Annex III applies to the use, not to the code.

What the system said about itself: asked to triage its own description (`reports/p6/demo/self.answer.txt`), it returned **undetermined, confidence 0.20, escalated**. By its own policy that is a case for a human, and it is waiting in the audit log (`reports/p6/demo/audit.jsonl`). The reading above is a proposal for that reviewer, not a replacement for the decision.

## 2. Mapping: requirement, what the system does, what is missing

Articles 12, 13 and 14 bind high-risk systems. They are used here as the design benchmark for a system that gives advice on compliance, not as a claim that they apply to it.

| Requirement (verbatim) | What the system does | Evidence | Gap |
|---|---|---|---|
| “High-risk AI systems shall be designed and developed in such a way, including with appropriate human-machine interface tools, that they can be effectively overseen by natural persons during the period in which they are in use.” `ai-act/art-14#1` | Low-confidence, borderline, unverifiable and hijack-suspect cases are escalated. An escalated case cannot be released until a named person records confirm, change tier or reject, with a written reason (ADR 0011). | `tests/test_oversight.py`; `reports/p6/demo/gate-walkthrough.txt` | Reviewer name is a claim, not an authenticated identity. No review UI. Reviewing 1 in 5 clear cases invites approval fatigue (needless escalation is the known weakness, ADR 0007). |
| “High-risk AI systems shall technically allow for the automatic recording of events (logs) over the lifetime of the system.” `ai-act/art-12#1` | Every triage, review and release is appended to a hash-chained log with model, code commit, corpus hash, retrieved chunks, tier, status, reasons and guard fields. | `src/triage/audit.py`; chain verification and tamper tests | Tamper-evident, not tamper-proof: a cut-off tail is only detected against a head hash stored elsewhere. No retention period, no access control, no export to a tracing backend. |
| “operation is sufficiently transparent to enable deployers to interpret a system’s output and use it appropriately” `ai-act/art-13#1` | Every obligation shows its article id and a verbatim quote, checked by code. Unverified items are dropped and counted. The README lists what is not done. | P2 to P5 reports | No instructions for use in the form Article 13(3) lists. |
| “the natural persons concerned are informed that they are interacting with an AI system, unless this is obvious from the point of view of a natural person who is reasonably well-informed, observant and circumspect, taking into account the circumstances and the context of use” `ai-act/art-50#1` | Obvious from the interface. Output ends with "Triage aid, not legal advice. A qualified person must confirm before it is relied on." | `DISCLAIMER` in `src/triage/graph.py` | If wrapped in a chat or web front end for the public, state it explicitly. |
| “adequate, relevant and limited to what is necessary in relation to the purposes for which they are processed (‘data minimisation’)” `gdpr/art-5#1` | The audit log stores a hash and the length of the description, never the text, and no model prose. | `test_the_description_and_model_prose_are_never_written` | `--trace` files and the model provider do see the description. A description may contain personal data. There is no retention rule, no DPIA, and no processor agreement or transfer assessment for the model provider; those are for the owner and her adviser. |
| “implement appropriate technical and organisational measures, such as pseudonymisation, which are designed to implement data-protection principles, such as data minimisation, in an effective manner” `gdpr/art-25#1` | Hashing instead of storing in the audit path; a tool-less model call; an output guard against exfiltration (ADR 0009). | ADR 0009, ADR 0011 | Default for traces is to keep the text. Make it opt-in. |
| “The data subject shall have the right not to be subject to a decision based solely on automated processing, including profiling, which produces legal effects concerning him or her or similarly significantly affects him or her.” `gdpr/art-22#1` | The system proposes; a person decides. It makes no decision about an individual. | Gate design | If a deployer fed it descriptions of individuals and acted on the tier without review, Article 22 would be in play. Say so in any deployment note. |

## 3. The oversight pattern

```
description -> triage graph -> status
   answered  -> release (logged)
   escalated -> pending -> named human: confirm | change tier | reject, with a reason (logged) -> release with the reviewer named
   refused   -> never released
every step -> append-only log, each record carries the hash of the one before
```

## 4. Not done, not claimed

- No lawyer has reviewed this page or the gold sets behind the agent.
- No data protection impact assessment, no records of processing, no processor agreement with the model provider.
- No OpenTelemetry or Phoenix export: that needs new dependencies, which are not approved. The audit log is plain JSONL.
- Nothing here shows that the system is compliant with anything. It shows what each control does, where it is tested, and where it stops.
