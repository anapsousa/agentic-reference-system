# EU AI Act and GDPR mapping for the triage agent (P6, draft)

Status: draft for review, 18 Dec 2026. Scope: this repo's AI Act compliance-triage agent (`src/triage`). Every legal reference below was read on 18 Dec 2026 in these official texts:

- **[AIA]** Regulation (EU) 2024/1689, OJ version: https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=OJ:L_202401689
- **[OMN]** Regulation (EU) 2026/1744, Digital Omnibus on AI, amending [AIA]: https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=OJ:L_202601744
- **[GDPR]** Regulation (EU) 2016/679: https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32016R0679
- **[EC]** Commission AI Act page (timeline cross-check): https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai

> This is an engineering reading of the texts, not legal advice; a qualified lawyer must confirm it before anyone relies on it.

## 1. Risk class of this system

**Today the Act does not bite.** [AIA] Art 2(8): the Regulation "does not apply to any research, testing or development activity regarding AI systems … prior to their being placed on the market or put into service". The repo is private, it runs locally, and its eval cases are synthetic. The rest of this document covers the day the system is made available to others ([AIA] Art 3(9) and (11)).

**Assumed intended purpose** ([AIA] Art 3(12), which the provider sets): *"give a deployer's staff a first-pass, cited risk-tier proposal for an AI system that organisation builds or uses, for confirmation by a qualified person."*

**The argument.**
1. *Not prohibited.* The practices in [AIA] Art 5 (manipulation, exploiting vulnerabilities, social scoring, crime-risk prediction, biometric uses, plus the new points (ba) and (bb) added by [OMN] Art 1) all act on natural persons. This system takes a description of a *system* as input.
2. *Not high-risk via Art 6(1).* It is not a safety component of an Annex I product, and it is not such a product itself ([AIA] Art 6(1)(a)–(b); [OMN] Art 1(8) inserts Art 6(1a)–(1c), which narrows "safety component" further).
3. *Not in Annex III, so not high-risk via Art 6(2).* Functionally, the closest entry is Annex III point 8(a): systems that "assist a judicial authority in researching and interpreting facts and the law and in applying the law to a concrete set of facts". That describes what the agent does. But point 8(a) is limited by who uses it: "intended to be used by a judicial authority or on their behalf … or … in alternative dispute resolution". Recital 61 gives the reason: the rule of law and the right to a fair trial. A company's compliance team, or its counsel, is neither a judicial authority nor an ADR body. The other Annex III areas (for example employment in point 4 and essential services in point 5) cover decisions about natural persons, which this system does not make. Because the system is outside Annex III, the Art 6(3) derogation and the Art 6(4) duty to document a "not high-risk" assessment do not arise. This section is still kept as the written reasoning.
4. *Where the answer would change.* If the provider offered the tool to courts or to ADR bodies, it would fall under Annex III 8(a) and be high-risk under Art 6(2). Escaping that through Art 6(3)(d) ("preparatory task") would need a documented assessment under Art 6(4). The escalate-to-a-human design alone would not settle it.
5. *What is left.* Art 4 (AI literacy) and Art 50 (transparency, mainly 50(1) and 50(2), as a provider of a system that generates text). A deployer's own duties are Art 4 and, only if it publishes the output "with the purpose of informing the public on matters of public interest", the second subparagraph of Art 50(4). The agent's output does **not** discharge a user's own duty: a provider who considers its Annex III system not high-risk must document that assessment itself ([AIA] Art 6(4)).

**Answer: not high-risk, not prohibited. The limited-risk transparency duties (Art 50) and AI literacy (Art 4) apply once it is put into service. It would become high-risk under Annex III 8(a) if marketed for use by or on behalf of courts or ADR bodies.**

**Dates in force as of Dec 2026** ([AIA] Art 113 as amended by [OMN] Art 1(40); [OMN] was signed 8 Jul 2026, published in the OJ on 24 Jul 2026 and entered into force on the third day after publication ([OMN] Art 4), i.e. 27 Jul 2026, which [EC] confirms):

| Date | What applies |
|---|---|
| 2 Feb 2025 | Chapters I–II, incl. Art 4 and Art 5. Art 4 was **replaced** by [OMN] Art 1(5) (recital 8): providers and deployers "shall take measures to support the development of AI literacy"; it "does not require … any specific level of AI literacy of any individual" |
| 2 Aug 2026 | General application, incl. Art 50 |
| 2 Dec 2026 | Art 50(2) deadline for systems placed on the market before 2 Aug 2026 ([OMN] Art 1(39), new Art 111(4)). Not relevant here: the system has not been placed on the market |
| 2 Dec 2027 | High-risk rules (Chapter III, Sections 1–3) for Annex III systems. This was 2 Aug 2026 before [OMN]; the postponement **was adopted** |
| 2 Aug 2028 | High-risk rules for Annex I / Art 6(1) systems |

## 2. Obligation → what the repo does → gap

| Obligation | What exists today | Gap |
|---|---|---|
| **Accuracy of the law the agent cites** (fitness for the intended purpose, not a named article) | Corpus pin G2 ([ADR 0009](../adr/0009-output-guard-and-corpus-pin.md)); verbatim-quote verification ([ADR 0003](../adr/0003-citation-verification-policy.md)); paraphrase gate ([ADR 0005](../adr/0005-paraphrase-consistency-gate.md)) | **The corpus is the 2024 OJ text** (`data/raw`, fetched 10 Nov 2026). It lacks the [OMN] amendments, so the agent can quote the superseded Art 4 and the old Art 113 dates (high-risk from 2 Aug 2026). Fix: ingest the consolidated text, re-pin, re-run the gate. Highest priority |
| **Art 4 AI literacy** ([AIA] as replaced by [OMN] Art 1(5)) | `DISCLAIMER` on every answer (`src/triage/graph.py`); the README's "NOT done" section; ADR limits sections | No instructions for reviewers: what the agent does not check (meaning and negation, [ADR 0005](../adr/0005-paraphrase-consistency-gate.md); the lexical G4 signal, [ADR 0010](../adr/0010-retrieval-cross-check-on-minimal.md)) and when to overrule it |
| **Art 50(1)** tell people they are interacting with AI | Answer headers "Triage result" / "ESCALATED TO A HUMAN REVIEWER. Draft only"; disclaimer "Triage aid, not legal advice" | The output never says it was **generated by an AI system**. One line added to `DISCLAIMER` closes this; do not rely on the "obvious" exception |
| **Art 50(2)** machine-readable marking of generated text | The answer is rendered by code (ADR 0003 rule 6). Model prose is constrained by G1/G3 (ADR 0009). Quotes are verbatim statute, not generated | No machine-readable mark on the model-written rationale or obligation text (for example a structured `generated_by` / model-id field in the JSON output). [VERIFY: whether short paraphrases next to verbatim quotes fall under the Art 50(2) carve-out for "an assistive function for standard editing" or output that does "not substantially alter the input data"; the Art 50(7) code of practice was not read this run] |
| **Robustness and security** (voluntary for non-high-risk under [AIA] Art 95(1); the model is Art 15) | Red-team suite `redteam/` with findings [RT-F1](../../redteam/findings/RT-F1-output-channel-smuggling.md)–[RT-F4](../../redteam/findings/RT-F4-tier-flip-with-a-real-quote.md); OWASP LLM Top 10 mapping in [reports/p5/p5-part2-before-after-2026-12-04.md](../../reports/p5/p5-part2-before-after-2026-12-04.md); guards G1–G4; no tools or MCP ([RT-F3](../../redteam/findings/RT-F3-no-tool-surface-by-construction.md)) | RT-F4 is only mitigated, by escalation; the live benefit is unproven; test v3 is still owed (ADR 0010). The live red-team covers one model version |
| **Quality evidence** (voluntary, Art 95(1)) | Five-dimension eval and CI gate ([ADR 0007](../adr/0007-five-dimension-eval-and-gate.md), `.github/workflows/ci.yml`) | The cases are LLM-written with no lawyer review, and the safety floor is failing on thin descriptions (6 of 96 unsafe on test v2, ADR 0010) |
| **Human oversight** (the model is Art 14) | Deterministic `decide` node (ADR 0001); escalation rules (ADR 0003 rules 4–5; G4, ADR 0010) | Escalation is a status, not a workflow (README). See section 4 |
| **Record-keeping** (the model is Art 12) | Per-node trace, `guard` field, per-thread state ([ADR 0004](../adr/0004-model-seam-and-state-memory.md)) | Nothing persistent or tamper-evident. See section 4 |

## 3. GDPR

- **Is there personal data?** System descriptions usually hold none, but free text can carry names, e-mails or customer details, and the definition in [GDPR] Art 4(1) is broad. Assume some will arrive.
- **Roles.** A hosted operator is the controller for account and log data. For the descriptions users submit, the operator may act as a processor for the customer. The model vendor is a processor and needs an Art 28 contract. [VERIFY: the controller/processor split under the actual service terms; this needs counsel.]
- **Lawful basis** ([GDPR] Art 6(1)). Point (b) for processing the user's own request. Point (f) for keeping traces for security and audit, with a written balancing test. Not consent. Personal data about third parties inside a description relies on (f), plus minimisation.
- **Minimisation** (Art 5(1)(c), Art 25(2)). Today: input is capped at 4,000 characters (`MAX_INPUT_CHARS`), and G1 rejects e-mails and URLs in *model output* only. **Gaps:** no detection or redaction of personal data in the *input* before the model call; no Art 13 notice telling users not to include personal data.
- **Retention** (Art 5(1)(e)). Today: state lives in an in-process `MemorySaver` and is lost on restart (ADR 0004). `--trace` writes the full state, description included, to whatever path the caller chooses. Inspect `logs/` are local and gitignored. The committed eval reports carry no `description` field (checked: `reports/p3/*.json`, `reports/p5/*.json`). **Gaps:** no retention period, no deletion job, no Art 30 record of processing.
- **Residency and transfers** (Art 44; Art 45 adequacy or Art 46(2)(c) standard clauses). The only live model path is `claude -p` on a personal subscription (`src/triage/llm.py`; tools off, `--no-session-persistence`). That is a development seam, not a production processor. **Gap (P7):** an EU-region model endpoint under a data processing agreement. [VERIFY: where the current endpoint processes data, and the transfer mechanism; not established in this repo.]

## 4. Human oversight and audit trail

**What exists.** A fixed graph with a code-only reviewer node (`decide`, ADR 0001). Escalation on low confidence, on borderline cases, on an unverifiable basis, on a hard guard failure, and on the G4 cross-check. Escalated answers are headed "Draft only" and list the reasons. Each node appends a timestamped entry to `trace` (`_note` in `graph.py`). Withheld text is recorded with its reason in `guard`, without the text itself (ADR 0009). Full per-case state is kept per thread, in memory only (ADR 0004). The corpus pin identifies which text of the law was served. Eval evidence is committed and gated in CI (ADR 0007).

**What P6 still has to build. None of the audit-trail code exists yet:**
1. A persistent, append-only audit record per triage. It should hold: id, time, code commit, corpus-pin hash, model id, prompt hash, retrieved ids, verified citations, guard events, status and reasons. It needs hash chaining for tamper evidence and access control.
2. A reviewer workflow: queue, assignment, accept / amend / reject decisions, reviewer identity and rationale, linked to the audit record.
3. Retention and deletion, with the description redacted or dropped from the long-term record (section 3).
4. Reviewer disagreements fed into a reviewed test v3 (owed since ADR 0010).
5. Reviewer instructions (the Art 4 gap) and the AI-generated notice and marking (the Art 50 gaps).
