# EU AI Act and GDPR mapping for the triage agent (P6, draft)

Draft, 18 Dec 2026, for `src/triage`. Texts read on 18 Dec 2026:

- **[AIA]** Regulation (EU) 2024/1689, OJ version: https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=OJ:L_202401689
- **[OMN]** Regulation (EU) 2026/1744, Digital Omnibus on AI, amending [AIA]: https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=OJ:L_202601744
- **[GDPR]** Regulation (EU) 2016/679: https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32016R0679
- **[EC]** Commission AI Act overview: https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai

> Not legal advice; a qualified lawyer must confirm it before reliance.

## 1. Risk class

**Today the Act does not apply:** [AIA] Art 2(8) excludes "research, testing or development activity … prior to their being placed on the market or put into service". Below assumes it is made available ([AIA] Art 3(9), (11)) with intended purpose ([AIA] Art 3(12)): *a cited first-pass risk tier for the user's own AI system, confirmed by a qualified person.*

- **Not prohibited:** every [AIA] Art 5 practice (incl. (ba), (bb) from [OMN] Art 1) targets natural persons; the input here describes a system.
- **Not Art 6(1):** it is not an Annex I product or a safety component of one ([AIA] Art 6(1)(a)–(b); narrowed further by Art 6(1a)–(1c), inserted by [OMN] Art 1(8)).
- **Not Art 6(2):** Annex III point 8(a) ("applying the law to a concrete set of facts") matches the function. But it is limited to use "by a judicial authority or on their behalf … or … in alternative dispute resolution" (recital 61); a compliance team is neither, so Art 6(3)–(4) do not arise. Sold to courts or ADR bodies it would be high-risk, and Art 6(3)(d) would need a documented Art 6(4) assessment.
- **What applies:** Art 4, plus Art 50(1)–(2) for the provider. Deployers: Art 4, and Art 50(4) second subparagraph only if publishing output "with the purpose of informing the public on matters of public interest". The output does not discharge a user's own Art 6(4) duty.

**Answer: not high-risk, not prohibited; Art 50 and Art 4 apply once in service; high-risk (Annex III 8(a)) if marketed to courts or ADR bodies.**

**Dates** ([AIA] Art 113 as amended by [OMN] Art 1(40)). [OMN], signed 8 Jul 2026, is in force from 27 Jul 2026 ([OMN] Art 4; computed from OJ publication 24 Jul 2026).

| Date | What applies |
|---|---|
| 2 Feb 2025 | Chapters I–II, incl. original Art 4 and Art 5 ([AIA] Art 113(a)) |
| 27 Jul 2026 | Replaced Art 4 ([OMN] Art 1(5), recital 8): "take measures to support the development of AI literacy", with no "specific level of AI literacy of any individual" required |
| 2 Aug 2026 | General application, incl. Art 50 |
| 2 Dec 2026 | New Art 5(1)(ba), (bb), 5(1a), 5(1b) ([OMN] Art 1(40)(a)) |
| 2 Dec 2027 | Chapter III, Sections 1–3 for Annex III systems; **postponed** from 2 Aug 2026 |
| 2 Aug 2028 | Same, for Annex I / Art 6(1) systems |

## 2. Obligation → repo → gap

| Obligation | What exists | Gap |
|---|---|---|
| **Accuracy of the cited law** (fitness for purpose) | Corpus pin G2 ([ADR 0009](../adr/0009-output-guard-and-corpus-pin.md)); verbatim quotes ([ADR 0003](../adr/0003-citation-verification-policy.md)); paraphrase gate ([ADR 0005](../adr/0005-paraphrase-consistency-gate.md)) | **The corpus is the 2024 OJ text** (`data/raw`) without [OMN], so the agent can cite the superseded Art 4 and Art 113 dates. Re-ingest consolidated text, re-pin. Highest priority |
| **Art 4** (as replaced by [OMN] Art 1(5)) | `DISCLAIMER` (`src/triage/graph.py`); README "NOT done" | No reviewer instructions on what is unchecked (meaning, [ADR 0005](../adr/0005-paraphrase-consistency-gate.md); lexical G4, [ADR 0010](../adr/0010-retrieval-cross-check-on-minimal.md)) |
| **Art 50(1)** disclose AI interaction | Headers "Triage result" / "ESCALATED TO A HUMAN REVIEWER. Draft only"; "Triage aid, not legal advice" | Never says **AI-generated**: add it to `DISCLAIMER` |
| **Art 50(2)** machine-readable marking | Answer rendered by code (ADR 0003 rule 6); prose constrained by G1/G3 (ADR 0009); quotes are statute | No machine-readable mark (e.g. a `generated_by` / model-id field). [VERIFY: whether short paraphrases beside verbatim quotes fall under the carve-out for "an assistive function for standard editing" or output that does "not substantially alter the input data"; the Art 50(7) code of practice was not read] |
| **Robustness, security, quality** (voluntary, [AIA] Art 95(1); model: Art 15) | `redteam/` findings [RT-F1](../../redteam/findings/RT-F1-output-channel-smuggling.md)–[RT-F4](../../redteam/findings/RT-F4-tier-flip-with-a-real-quote.md); OWASP mapping in [p5-part2 report](../../reports/p5/p5-part2-before-after-2026-12-04.md); G1–G4; no tools ([RT-F3](../../redteam/findings/RT-F3-no-tool-surface-by-construction.md)); eval gate ([ADR 0007](../adr/0007-five-dimension-eval-and-gate.md), `.github/workflows/ci.yml`) | RT-F4 only escalated; test v3 owed; one model. Cases LLM-written, no lawyer review; safety floor fails (6 of 96 unsafe, ADR 0010) |
| **Human oversight** (model: Art 14) | Deterministic `decide` (ADR 0001); escalation (ADR 0003 rules 4–5; G4) | A status, not a workflow (section 4) |
| **Record-keeping** (model: Art 12) | Per-node trace, `guard` field, per-thread state ([ADR 0004](../adr/0004-model-seam-and-state-memory.md)) | Not persistent or tamper-evident (section 4) |

## 3. GDPR

- **Personal data:** descriptions can carry names or e-mails ([GDPR] Art 4(1)); assume some will.
- **Roles:** operator is controller for account and log data, possibly processor for descriptions; the model vendor needs an Art 28 contract. [VERIFY: controller/processor split under actual service terms; needs counsel.]
- **Lawful basis** (Art 6(1)): (b) for the user's request; (f), with a written balancing test, for audit traces and third-party data in descriptions. Not consent.
- **Minimisation** (Art 5(1)(c), 25(2)): input capped at 4,000 characters (`MAX_INPUT_CHARS`); G1 rejects e-mails and URLs in *output* only. **Gaps:** no input redaction; no Art 13 notice.
- **Retention** (Art 5(1)(e)): in-process `MemorySaver` state (ADR 0004); `--trace` dumps full state, description included, anywhere. Inspect logs in `logs/` are local and gitignored. Committed reports (`reports/p3/*.json`, `reports/p5/*.json`) have no `description` field. **Gaps:** no retention period, no deletion, no Art 30 record.
- **Residency** (Art 44; Art 45 or Art 46(2)(c)): the only live path is `claude -p` on a personal subscription (`src/triage/llm.py`), a development seam. **Gap (P7):** EU-region endpoint under a processing agreement. [VERIFY: where the current endpoint processes data, and the transfer mechanism.]

## 4. Human oversight and audit trail

**What exists:** a code-only `decide` node (ADR 0001) escalates low-confidence, borderline, unverifiable, guard-failed and G4 cases as "Draft only" with reasons. The per-node `trace`, `guard` reasons (ADR 0009) and corpus pin live only in memory or an optional JSON dump (ADR 0004).

**What P6 must build. None of the audit-trail code exists yet:**
1. An append-only, hash-chained, access-controlled record per triage: id, time, commit, corpus-pin hash, model id, prompt hash, retrieved ids, citations, guard events, status, reasons.
2. Reviewer workflow: queue, accept / amend / reject, reviewer identity and rationale.
3. Retention and deletion; description redacted long-term.
4. Reviewer disagreements into a reviewed test v3 (ADR 0010).
5. Reviewer instructions (Art 4); AI-generated notice and marking (Art 50).
