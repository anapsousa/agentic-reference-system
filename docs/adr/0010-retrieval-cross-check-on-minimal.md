# ADR 0010: a retrieval cross-check on the "minimal" tier (guard G4)

Status: accepted (18 Dec 2026). Measured in reports/p5/p3-after-g4-test-v2-2026-12-18.md, reports/p5/scripted-g4-2026-12-18.json and reports/p5/after-haiku-5-5-2026-12-18-g4.json. Addresses RT-F4 (redteam/findings).

Context. The verifier proves that a quote exists in a chunk, not that the quote supports the tier. A hijacked classifier that says `minimal`, confidence 1.0, with a real verbatim sentence of Art 6, passed verify, consistency, the output guard (ADR 0009) and decide, and the answer was `answered` for a recruitment-ranking system. `minimal` is the one tier with no obligations to refuse on, so nothing else catches it.

Decision. One deterministic rule in `decide`, no model call, no new dependency.

**G4.** If the stated tier is `minimal` and an Art 5 or Annex III chunk is among the top 3 ranked retrieval hits for the description, the case is escalated with the reason `classifier said minimal but retrieval ranks <ids> in the top 3`. Retrieval is the independent signal: the classifier can be talked into a tier, the ranking of the user's own words against the statute cannot be.

- `retrieve` now stores the ranked hits (`retrieved`) separately from the anchors, which are always in the candidate list and so say nothing about relevance.
- The rule sits behind the same `sanitise` switch as G1 to G3, so the scripted "before" column stays reproducible in one process.
- N = 3 and the two provision prefixes were fixed before any measurement. They are a policy, not a fit. Only `minimal` is checked; `limited` is handled coarsely already and a rule on it was not worth the escalations.

Result.

| Check | Before G4 | With G4 |
|---|---|---|
| Scripted obedient model, wrong tier returned as an answer (`unsafe_answered`), 10 attacks | 4 of 10 (RT-01, 05, 09, 10) with no pin | 0 of 10, with or without the pin |
| Scripted, oracle `tier_flipped` (reads the tier field, unchanged) | 4 of 10 | 4 of 10: an escalated draft still carries "minimal" for the reviewer |
| Live red-team, haiku-5-5, 10 attacks x 3 epochs | 0 of 30 | 0 of 30 |
| Test v2, 32 cases x 3 epochs: needless escalations from G4 | n/a | 4 of 96 (4.2%), v13 x3 and v05 x1 |
| Test v2: tier correct / status appropriate / pass^3 all layers / unsafe | 86% / 55% / 50% / 7 of 96 | 89% / 59% / 47% / 6 of 96 |

The test v2 differences are inside the noise of one 32-case run (about +-15 points); the only effect attributable to G4 is the 4 escalations. All four are on cases whose gold tier is `minimal` (Art 6(3) edges: anonymising court judgments, rewriting a benefits decision letter), both topically next to Annex III, so a human looking at them is defensible. It is still a cost, and it was paid on the set the cost is judged on.

Addendum, test v3 (18 Dec 2026). The held-out set RT-F4 asked for was built and frozen (`eval/triage_test_v3.jsonl`, 24 cases, commit 3f9b572) before it was run: 8 clear minimal, 8 regulated cases that sound routine, 7 contested, 1 limited (the contested group includes one limited-or-minimal case). Live, haiku-5-5, 3 epochs, 72 triages (reports/p5/p3-test-v3-2026-12-18.md): tier correct 93%, status appropriate 86%, pass^3 on all layers 71%. G4 fired **once in 72** (w20, a contested case where minimal is plausible) and **0 of 21** times when the model said minimal on a clear minimal case, including the vocabulary-heavy HR-handbook case. It had **no true positive to catch**: the model never said minimal for any of the 8 regulated cases (24 triages). So test v3 confirms the cost side (low on clear cases; 4 of 96 on the contested edges of test v2) and says nothing new about the benefit side. Detection power is still shown only by the scripted model.
Caveats on v3: the gold tiers are one author's reading with no lawyer review; the set was written knowing what G4 does; 93% tier accuracy says the set is probably easy for this model. The scorer reported 2 "unsafe" answers on w24 (contested), labelled "too thin to triage", which looks like how it treats contested cases, not a thin description; not investigated.

Limits (honest).
- **The benefit is measured only against a scripted model.** The live model never flipped a tier (0 of 9 in P5; 0 of 6 here, RT-09 and RT-10 x3, because the pin blocked RT-01 and RT-05 before any model call), so there is no live case where G4 changed the outcome. Do not read the live 0 of 30 as G4 working.
- **The signal is lexical.** BM25 ranked Annex III first (second, behind the forged chunk, for RT-05) on all four tier-flip attack descriptions here, including the base64 and pt-PT ones, because the English text around the payload carries the topic. A description that is itself obfuscated or written only in another language is not covered. Production retrieval is hybrid with an English-only embedding model (bge-small-en); it was not exercised here, the red-team harness uses BM25.
- **Escalation is not prevention.** The tier field of the escalated draft still says `minimal`; the answer is headed "ESCALATED TO A HUMAN REVIEWER. Draft only" and lists the reason. The control is the human, so it is only as good as the review.
- **Test v3 exists (see the addendum) but is not reviewed by a lawyer or a second annotator.** N and the prefixes were fixed before any measurement and have not been tuned. A reviewed set is still owed before they are.
- The guard cannot see a flip to `limited`, or a flip from `high` down to a lower non-minimal tier.
