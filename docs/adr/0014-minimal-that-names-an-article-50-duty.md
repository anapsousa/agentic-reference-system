# ADR 0014: "minimal" that names an Article 50 duty goes to a person (guard G5)

Status: accepted (28 Dec 2026).

Context. On 28 Dec, one P3 sample (h28, epoch 2) answered `minimal` for a hotel chatbot. Its basis was Art 50(1) and it listed Art 50 obligations; the rationale said the duty applies but that no rule makes the case `limited`. The answer reached the user (`answered`): 1 unsafe of 87. The same code had 0 unsafe earlier that day, so the model does this only sometimes.

Decision. **G5.** If the stated tier is `minimal` and the basis chunk or any proposed obligation is in AI Act Art 50, `decide` escalates. It reads the chunk ids, not the rationale (a rationale may name Art 50 to say it does not apply). Proposed obligations count even if their quote fails verification. It sits behind the same `sanitise` switch as G1 to G4. No model call, no new dependency.

Rejected. Rewriting the tier to `limited`: the code would be choosing a legal classification; escalating leaves it to a person (same stance as G4).

Held-out set. `eval/triage_test_v4.jsonl` (23 cases: 10 limited, 6 minimal, 3 high, 2 prohibited, 2 thin) was committed before it was run. It was written by the same LLM that wrote the guard, knowing what the guard does, and no lawyer has reviewed it.

Limits. G5 does not fire if the model names Art 50 only in its prose. The escalated draft still says `minimal`. It says nothing about a too-lenient `limited` or `high`. A model that lists Art 50 obligations for a system that truly has none causes a needless escalation.

Results (28 Dec, haiku-5-5, 3 epochs, each set run once on the frozen commit 0a17acd).

| | original held-out (29 cases) | v4 (23 cases) |
|---|---|---|
| Unsafe answers | 0 of 87 | 0 of 69 |
| Tier correct | 97% | 93% |
| Answer or escalate appropriate | 76% | 48% |
| Citations verified | 100% | 100% |
| G5 fired | 0 | 5 (2 on `limited` cases answered `minimal`, 3 on one `minimal` case, x15) |

The live runs do not show a benefit: every time G5 fired, the case already had another reason to escalate, so no outcome changed. The evidence that G5 closes the h28 failure is deterministic: unit tests, and a replay of the failing sample's recorded model replies, which is now escalated. Answer or escalate appropriate is low on v4, mostly from the classifier's own `borderline` flag; it has no gate floor and needs its own look.
