# Governance one-pager: the triage agent against the EU AI Act and the GDPR

Reference system for the agentic AI principal track, P6, 18 Dec 2026. **Draft for the owner's review. Not legal advice and not reviewed by a lawyer.** This page merges the controls built in P6 with an automated draft mapping (PR #12, 18 Dec) that covered more law. Its Digital Omnibus claims were re-checked against the Official Journal text on 18 Dec 2026.

How quotations are checked. A quotation followed by a `chunk-id` is verified verbatim against the pinned corpus (`data/processed/chunks.jsonl`, the **2024 Official Journal text**) by `tests/test_governance_doc.py`. Quotations from Regulation (EU) 2026/1744 (the Digital Omnibus, "OMN") were read from https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=OJ:L_202601744 and are **not** machine-checked, because the corpus does not contain that text.

## 1. What the system is, and its risk class

An agent that reads a plain-language description of an AI system and proposes a risk tier with verified citations. It does not decide anything about a person. Its output is a draft for a human.

My reading of its class (the author's reading, **not** the system's output and not confirmed by anyone qualified):

- **Scope today.** The Act “does not apply to any research, testing or development activity regarding AI systems or AI models prior to their being placed on the market or put into service” `ai-act/art-2#3` (Art 2(8)). While this is a reference system for a build track, the Act does not apply to it. The rest of this section assumes it is made available to others.
- **Not prohibited.** It performs no Article 5 practice. The omnibus adds Art 5(1)(ba) and (bb) (non-consensual intimate imagery) from 2 Dec 2026 (OMN Art 1(7), Art 1(40)); neither is about this function.
- **Not Art 6(1).** It is not an Annex I product or a safety component of one.
- **Annex III point 8(a) matches the function but not the user.** (Correction: an earlier version of this page said no Annex III area was relevant. That was wrong.) Point 8(a) covers “AI systems intended to be used by a judicial authority or on their behalf to assist a judicial authority in researching and interpreting facts and the law and in applying the law to a concrete set of facts, or to be used in a similar way in alternative dispute resolution” `ai-act/anx-III#4`. A compliance team is neither a judicial authority nor an ADR body. **Marketed to courts or ADR bodies it would be high-risk**, and the class would have to be redone.
- **Article 50.** Art 50(1) applies in principle (it interacts directly with a person) but the person typing into a command line knows it is an AI, the “obvious” exception in the text. Art 50(2) (marking of generated text) is a separate open point, see the table.
- **So: not high-risk and not prohibited, with Art 4 and Art 50 applying once it is in service, and high-risk if it is sold to courts or ADR bodies.** It would also change class if reused to screen people (employment, benefits, education), because then Annex III applies to the use, not to the code.

What the system said about itself: asked to triage its own description (`reports/p6/demo/self.answer.txt`) it returned **undetermined, confidence 0.20, escalated**. By its own policy that is a case for a human, and it is waiting in the audit log (`reports/p6/demo/audit.jsonl`). The reading above is a proposal for that reviewer, not a replacement for the decision.

## 2. The corpus is out of date (highest priority)

The agent cites the text in `data/raw`, which is the 2024 OJ version. The Digital Omnibus on AI, Regulation (EU) 2026/1744, was published on 24 Jul 2026 and entered into force on 27 Jul 2026 (third day after publication, OMN Art 4; the date is computed, not stated). What it changes that matters here, read from the OJ text:

| Provision | In the pinned corpus (2024 text) | After the omnibus |
|---|---|---|
| Art 4, AI literacy | “Providers and deployers of AI systems shall take measures to ensure, to their best extent, a sufficient level of AI literacy of their staff” `ai-act/art-4#1` | Replaced (OMN Art 1(5)): providers and deployers “shall take measures to support the development of AI literacy of their staff”, and the duty “does not require providers or deployers to guarantee any specific level of AI literacy of any individual” |
| Art 113, Chapter III Sections 1 to 3 (high-risk requirements) | General application from 2 Aug 2026 | Annex III systems from **2 Dec 2027**, Annex I systems from **2 Aug 2028** (OMN Art 1(40)) |
| Art 113, Art 6(1) | “Article 6(1) and the corresponding obligations in this Regulation shall apply from 2 August 2027” `ai-act/art-113#1` | Folded into the 2 Aug 2028 date above |
| Art 5(1) | No (ba), (bb) | New points (ba), (bb), with 5(1a) and 5(1b), applying from **2 Dec 2026** (OMN Art 1(7), 1(40)) |

**Consequence:** the agent can give a user the superseded Art 4 wording and the superseded application dates, with a verified-verbatim quote of text that is no longer in force. The citation gate proves the quote is in the pinned text, not that the pinned text is current. **Fix, not done:** ingest the consolidated text, re-pin (`--write-pin`, a reviewed diff), re-run the retrieval and test v2 evaluations. Until then, every answer touching Art 4, Art 113 or the Art 5 list needs a human who knows about the omnibus.

## 3. Mapping: requirement, what the system does, what is missing

Articles 12, 13 and 14 bind high-risk systems. They are used here as the design benchmark. The Act itself encourages that for other systems: codes of conduct to “foster the voluntary application to AI systems, other than high-risk AI systems, of some or all of the requirements set out in Chapter III, Section 2” `ai-act/art-95#1`.

| Requirement | What the system does | Evidence | Gap |
|---|---|---|---|
| “High-risk AI systems shall be designed and developed in such a way, including with appropriate human-machine interface tools, that they can be effectively overseen by natural persons during the period in which they are in use.” `ai-act/art-14#1` | Low-confidence, borderline, unverifiable and hijack-suspect cases are escalated (`decide`, guard G4). An escalated case cannot be released until a named person records confirm, change tier or reject, with a written reason (ADR 0011). | `tests/test_oversight.py`; `reports/p6/demo/gate-walkthrough.txt` | Reviewer name is a claim, not an authenticated identity. No review queue or UI. One clear case in five escalates (ADR 0007), which invites approval fatigue. Reviewer disagreements do not yet feed a reviewed test v3 (ADR 0010). |
| “High-risk AI systems shall technically allow for the automatic recording of events (logs) over the lifetime of the system.” `ai-act/art-12#1` | Every triage, review and release is appended to a hash-chained log: model, code commit, corpus hash, retrieved chunks, tier, status, reasons, guard fields. | `src/triage/audit.py`; chain and tamper tests | Tamper-evident, not tamper-proof (a cut-off tail is only caught against a head hash stored elsewhere). No retention period, no access control, no prompt hash, no export to a tracing backend. |
| “operation is sufficiently transparent to enable deployers to interpret a system’s output and use it appropriately” `ai-act/art-13#1` | Every obligation shows its article id and a verbatim quote, checked by code. Unverified items are dropped and counted. The README lists what is not done. | P2 to P5 reports | No instructions for use in the form Art 13(3) lists. No reviewer instructions on what the checks do not cover (meaning, ADR 0005; the lexical signal in G4, ADR 0010). |
| Art 4, AI literacy (as replaced by OMN Art 1(5)) | The disclaimer line; the README's "NOT done". | `DISCLAIMER` in `src/triage/graph.py` | Same missing reviewer instructions as the row above. |
| “the natural persons concerned are informed that they are interacting with an AI system, unless this is obvious from the point of view of a natural person who is reasonably well-informed, observant and circumspect, taking into account the circumstances and the context of use” `ai-act/art-50#1` | Obvious from the interface. The output ends with "Triage aid, not legal advice. A qualified person must confirm before it is relied on." | `DISCLAIMER` | The text never says **AI-generated**. Adding it changes agent code and needs a new eval report (the gate). If wrapped in a chat or web front end, state it explicitly. |
| Art 50(2): “shall ensure that the outputs of the AI system are marked in a machine-readable format and detectable as artificially generated or manipulated” `ai-act/art-50#1` | Answers are rendered by code; the model's prose is constrained by G1 and G3 (ADR 0009); quotes are statute text. | ADR 0003, ADR 0009 | **No machine-readable mark** on the answer (for example a `generated_by` field). Open question for counsel: whether short paraphrases next to verbatim quotes fall under the carve-out for an assistive function or output that does not substantially alter the input. The draft flagged that the Art 50(7) code of practice was not read; I did not read it either. Also, the obligation starts to bite only once the system is placed on the market. |
| Security and robustness (voluntary, Art 95(1) above; model: Art 15) | `redteam/` findings RT-F1 to RT-F4; guards G1 to G4; no tools; eval gate. | ADR 0009, ADR 0010, `reports/p5/` | RT-F4 is mitigated by escalation only; test v3 is owed; one model. Test v2 shows unsafe answers (thin descriptions answered) both before and after P5: 7 of 96, then 6 of 96. |
| “adequate, relevant and limited to what is necessary in relation to the purposes for which they are processed (‘data minimisation’)” `gdpr/art-5#1` | The audit log stores a hash and the length of the description, never the text, and no model prose. | `test_the_description_and_model_prose_are_never_written` | `--trace` files and the model provider still see the description. A description may contain personal data (names, e-mails). Input is capped at 4,000 characters; nothing redacts it. |
| “implement appropriate technical and organisational measures, such as pseudonymisation, which are designed to implement data-protection principles, such as data minimisation, in an effective manner” `gdpr/art-25#1` | Hash instead of text in the audit path; a tool-less model call; an output guard against exfiltration (ADR 0009). | ADR 0009, ADR 0011 | Traces keep the text by default. Make that opt-in. |
| “The data subject shall have the right not to be subject to a decision based solely on automated processing, including profiling, which produces legal effects concerning him or her or similarly significantly affects him or her.” `gdpr/art-22#1` | The system proposes; a person decides. It makes no decision about an individual. | Gate design | If a deployer fed it descriptions of individuals and acted on the tier without review, Art 22 would be in play. Say so in any deployment note. |

## 4. GDPR points beyond minimisation

These come from the draft mapping and are proposals for counsel, not conclusions.

- **Personal data.** Descriptions can carry names or e-mail addresses; assume some will.
- **Roles.** The operator is probably controller for account and log data and possibly processor for descriptions; the model vendor would need an Art 28 contract. Depends on the actual service terms. Unverified, needs counsel.
- **Lawful basis (Art 6(1)).** The draft suggests (b) for the user's own request and (f), with a written balancing test, for audit records and third-party data inside descriptions, and not consent. Unverified, needs counsel.
- **Retention (Art 5(1)(e)).** In-process state lives in `MemorySaver` (ADR 0004); `--trace` dumps the full state, description included, to any path; Inspect logs in `logs/` are local and gitignored; committed reports carry no description field. **Gaps:** no retention period, no deletion routine, no Art 30 record of processing, no Art 13 information notice.
- **Residency (Art 44 to 46).** The only live path is `claude -p` on a personal subscription, a development seam. EU-region options and what they would cost are in `docs/deploy/p7-deployment.md`; none was bought or tested, and the transfer mechanism for today's path is unverified.

## 5. The oversight pattern

```
description -> triage graph -> status
   answered  -> release (logged)
   escalated -> pending -> named human: confirm | change tier | reject, with a reason (logged) -> release with the reviewer named
   refused   -> never released
every step -> append-only log, each record carries the hash of the one before
```

## 6. Not done, not claimed

- No lawyer has reviewed this page or the gold sets behind the agent.
- The corpus is not updated for the Digital Omnibus (section 2). This is the first thing to fix.
- No data protection impact assessment, no Art 30 record, no processor agreement with the model provider, no information notice, no retention rule.
- No OpenTelemetry or Phoenix export: that needs new dependencies, which are not approved. The audit log is plain JSONL.
- No machine-readable output mark, no "AI-generated" wording, no reviewer instructions, no review queue.
- Nothing here shows that the system is compliant with anything. It shows what each control does, where it is tested, and where it stops.
