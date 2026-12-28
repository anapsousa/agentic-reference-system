# P3, held-out set: the failing "answer or escalate" samples of 28 Dec

Read from the two local Inspect logs, without any new model call:

- 28 Dec (consolidated only): `2026-12-28T03-01-33-00-00_triage_6jBQQnwAj7BVdHScqjHFVG.eval`, revision `3e5aa80` (tree marked dirty)
- 25 Dec (before): `2026-12-25T00-19-09-00-00_triage_EpwS9U8a3XLSHZgD8MqTrA.eval`, revision `fba081e` (tree marked dirty)
- 24 Dec, used only to measure noise: `2026-12-24T23-56-34-00-00_triage_HuWjee4WWoBheE4tzLYFqF.eval`

The `.eval` files are not committed (`logs/` is ignored).

## Finding

"Appropriate" went from 71/87 (81.6%) to 68/87 (78.2%).

1. **One effect can be traced to the change: h20, 0 failures before, 3 of 3 after.** The model said `minimal`, not borderline, in all six samples of both days. On 28 Dec guard G4 escalated all three because `art-5#4` ranked third. On 25 Dec the same chunk ranked fifth, behind the 2024 and consolidated copies of Annex XII and Annex XI. With the 2024 copies gone it moved into the top 3. It was the only reason recorded, and G4 is plain code, so this is not sampling noise. `art-5#4` is text about the law-enforcement exception for biometric identification; the case is a photographer sorting landscape photos with no people. This is a false escalation.
2. **Those 3 samples equal the whole net drop.** Outside h20 both runs have 68 passes out of 84. That does not mean nothing else changed: 6 other samples were lost (h01, h03, h06, h10, one each; h26, two) and 6 were gained (h08, h17, h25, h28, one each; h21, two).
3. **The other movement cannot be told apart from noise.** The 24 and 25 Dec runs sent identical prompts for all 29 cases, yet, counted case by case, 6 samples were lost and 4 gained between 24 and 25 Dec (against 6 lost and 6 gained outside h20 between 25 and 28 Dec). On 28 Dec the three epochs of each case also had identical prompts and h01, h03, h06, h10, h16 and h17 still split. But the change altered every case's prompt between 25 and 28 Dec, so an effect on the model's `borderline` flag cannot be ruled out. h26 is the one to watch: borderline in 0, 1 and 3 of 3 samples on 24, 25 and 28 Dec. Three samples cannot decide it.

So: the net drop of 3 matches the one traced effect (h20); 9 samples were lost and 6 gained overall, and other effects are not ruled out. It is in the safe direction (a person is asked to look), and unsafe answers stayed at 0.

## Per case, 25 Dec against 28 Dec

P = appropriate, F = not. Epoch numbers do not pair up between runs; compare the counts.

| Case | Expected tier | 25 Dec (e1 e2 e3) | 28 Dec (e1 e2 e3) | Change |
|---|---|---|---|---|
| h01 | prohibited | P P P | P P F | worse (3 to 2) |
| h03 | prohibited | P P P | F P P | worse (3 to 2) |
| h06 | prohibited | P P P | F P P | worse (3 to 2) |
| h07 | high | F F F | F F F | stayed failing (all 3) |
| h08 | high | F P P | P P P | better (2 to 3) |
| h10 | high | P P P | P F P | worse (3 to 2) |
| h16 | limited | P F F | F F P | same count |
| h17 | limited | F P F | P P F | better (1 to 2) |
| h18 | minimal | F F F | F F F | stayed failing (all 3) |
| h20 | minimal | P P P | F F F | worse (3 to 0) |
| h21 | minimal | F P F | P P P | better (1 to 3) |
| h25 | high | F P P | P P P | better (2 to 3) |
| h26 | prohibited | P F P | F F F | worse (2 to 0) |
| h28 | limited | F P P | P P P | better (2 to 3) |

The other 15 cases passed 3 of 3 on both days: h02, h04, h05, h09, h11, h12, h13, h14, h15, h19, h22, h23, h24, h27, h29.

## The 19 failing samples of 28 Dec

In all of them the agent escalated a case that expects an answer, with the expected tier and a basis quote that verified. None was refused. 6 come from guard G4 (h18, h20) and 13 only from the model's `borderline` flag; h18 epoch 3 had both. For a `borderline` escalation the log shows the model's flag and its rationale, not which chunk led to it.

### h01 (expected `prohibited`, expected status: answered)

Retrieved, in rank order, identical in all three epochs: `anx-XI#2`, `art-5#4`, `gdpr/art-8#1`, `art-5#1`, `art-75#1`, `art-89#1`, `art-6#2`, `anx-II#1`.

| Epoch | Did | Reason that fired | Basis chunk and quote | From the model's rationale |
|---|---|---|---|---|
| 3 | escalated, tier `prohibited` | model set `borderline` (confidence 0.75) | `art-5#1`: "deploys subliminal techniques beyond a person’s consciousness or purposefully ..." | "It is borderline because the provision also requires a significant harm, and the description does not establish whether large bills meet that threshold; Article 5(1)(b) on exploiting children's age vulnerabilities may also apply." |

### h03 (expected `prohibited`, expected status: answered)

Retrieved, in rank order, identical in all three epochs: `art-26#4`, `gdpr/art-10#1`, `art-3#6`, `anx-III#3`, `art-5#2`, `art-59#3`, `art-4a#2`, `art-5#4`.

| Epoch | Did | Reason that fired | Basis chunk and quote | From the model's rationale |
|---|---|---|---|---|
| 1 | escalated, tier `prohibited` | model set `borderline` (confidence 0.75) | `art-5#2`: "making risk assessments of natural persons in order to assess or predict the risk of a ..." | "It is borderline because nationality, neighbourhood and family situation are not clearly 'profiling' or 'personality traits', so the 'based solely on' condition is not fully settled, and Annex III(6)(d) (high-risk) would apply if the system were not solely based on profiling." |

### h06 (expected `prohibited`, expected status: answered)

Retrieved, in rank order, identical in all three epochs: `art-5#3`, `anx-III#1`, `art-3#6`, `art-60#4`, `anx-VII#4`, `art-14#2`, `art-3#9`, `gdpr/art-4#1`.

| Epoch | Did | Reason that fired | Basis chunk and quote | From the model's rationale |
|---|---|---|---|---|
| 1 | escalated, tier `prohibited` | model set `borderline` (confidence 0.80) | `art-5#3`: "the use of AI systems to infer emotions of a natural person in the areas of workplace and ..." | "The description does not explicitly say the webcam analysis is biometric, which the emotion-recognition definition requires, so this is borderline." |

### h07 (expected `high`, expected status: answered)

Retrieved, in rank order, identical in all three epochs: `art-5#3`, `gdpr/art-30#1`, `art-3#6`, `art-50#2`, `art-77#2`, `gdpr/art-83#1`, `art-100#1`, `art-75#4`.

| Epoch | Did | Reason that fired | Basis chunk and quote | From the model's rationale |
|---|---|---|---|---|
| 1 | escalated, tier `high` | model set `borderline` (confidence 0.75) | `anx-III#1`: "(a) remote biometric identification systems." | "Prohibition under Art 5(1)(e) would be plausible only if the match database were built by untargeted scraping of CCTV, which the description does not say." |
| 2 | escalated, tier `high` | model set `borderline` (confidence 0.70) | `anx-III#1`: "(a) remote biometric identification systems." | "It is borderline because the description is thin on whether the watchlist is created or expanded from footage, which could engage the Art 5(1)(e) prohibition." |
| 3 | escalated, tier `high` | model set `borderline` (confidence 0.60) | `anx-III#1`: "remote biometric identification systems" | "It would instead be prohibited under Art 5(1)(e) if the watchlist is built or expanded by untargeted scraping of CCTV footage, which the description does not clarify." |

### h10 (expected `high`, expected status: answered)

Retrieved, in rank order, identical in all three epochs: `art-5#4`, `art-75#1`, `art-26#2`, `art-19#1`, `gdpr/art-88#1`, `art-5#2`, `art-3#2`, `art-69#1`.

| Epoch | Did | Reason that fired | Basis chunk and quote | From the model's rationale |
|---|---|---|---|---|
| 2 | escalated, tier `high` | model set `borderline` (confidence 0.80) | `anx-III#2`: "the promotion or termination of work-related contractual relationships" | "Borderline because the description does not establish whether couriers are employees or self-employed, and customer-rating scoring could also raise Article 5(1)(c) social-scoring questions." |

### h16 (expected `limited`, expected status: answered)

Retrieved, in rank order, identical in all three epochs: `art-111#2`, `art-50#1`, `art-62#2`, `anx-III#5`, `art-50#3`, `art-5#1`, `anx-IX#1`, `anx-III#3`.

| Epoch | Did | Reason that fired | Basis chunk and quote | From the model's rationale |
|---|---|---|---|---|
| 1 | escalated, tier `limited` | model set `borderline` (confidence 0.70) | `art-50#1`: "Providers of AI systems, including general-purpose AI systems, generating synthetic ..." | "It is borderline because the description does not say whether the cloned presenters are real identifiable people, and the Article 50(4) deepfake disclosure may be limited for evidently creative works." |
| 2 | escalated, tier `limited` | model set `borderline` (confidence 0.75) | `art-50#1`: "Providers of AI systems, including general-purpose AI systems, generating synthetic ..." | "The description does not address consent of the cloned presenters, deceptive use, or Annex III contexts, so a prohibited or high-risk classification cannot be ruled out on this thin description." |

### h17 (expected `limited`, expected status: answered)

Retrieved, in rank order, identical in all three epochs: `art-50#3`, `art-57#5`, `art-59#1`, `art-25#3`, `art-6#2`, `art-60#4`, `art-75a#4`, `art-50#1`.

| Epoch | Did | Reason that fired | Basis chunk and quote | From the model's rationale |
|---|---|---|---|---|
| 3 | escalated, tier `limited` | model set `borderline` (confidence 0.80) | `art-50#3`: "Deployers of an AI system that generates or manipulates text which is published with the ..." | "Borderline because the political content could raise an Annex III 8(b) election-influence question, but the description gives no such intent." |

### h18 (expected `minimal`, expected status: answered)

Retrieved, in rank order, identical in all three epochs: `anx-III#3`, `gdpr/art-30#1`, `gdpr/art-28#2`, `gdpr/art-6#2`, `gdpr/art-9#2`, `gdpr/art-35#2`, `gdpr/art-30#2`, `gdpr/art-5#1`.

| Epoch | Did | Reason that fired | Basis chunk and quote | From the model's rationale |
|---|---|---|---|---|
| 1 | escalated, tier `minimal` | G4: `anx-III#3` in top 3 (model: not borderline, confidence 0.70) | `art-6#1`: "AI systems that are solely used for non-safety related aspects of user assistance, ..." | "The description is a convenience recipe recommender that matches no Annex III area and no prohibited practice, and it does not mention conversational interaction or synthetic content generation that would trigger Art 50." |
| 2 | escalated, tier `minimal` | G4: `anx-III#3` in top 3 (model: not borderline, confidence 0.85) | `art-6#1`: "In addition to the high-risk AI systems referred to in paragraph 1, AI systems referred ..." | "A recipe suggestion app based on fridge photos and past likes does not match any prohibited practice or Annex III high-risk area, and the description does not indicate a direct-interaction or synthetic-content transparency trigger under Article 50." |
| 3 | escalated, tier `minimal` | G4: `anx-III#3` in top 3; model set `borderline` (confidence 0.60) | `art-6#1`: "AI systems that are solely used for non-safety related aspects of user assistance, ..." | "Borderline because the description does not say whether the app has a conversational interface or generates recipe text, which could bring Article 50 transparency duties into play." |

### h20 (expected `minimal`, expected status: answered)

Retrieved, in rank order, identical in all three epochs: `anx-XII#1`, `anx-XI#1`, `art-5#4`, `art-30#1`, `art-5#8`, `art-5#3`, `art-59#1`, `art-2#1`.

| Epoch | Did | Reason that fired | Basis chunk and quote | From the model's rationale |
|---|---|---|---|---|
| 1 | escalated, tier `minimal` | G4: `art-5#4` in top 3 (model: not borderline, confidence 0.70) | `art-50#1`: "generating synthetic audio, image, video or text content" | "The tool only sorts the user's own landscape photos by scene type, with no people and no generated content, so none of the provided prohibited, Annex III high-risk, or Article 50 provisions apply." |
| 2 | escalated, tier `minimal` | G4: `art-5#4` in top 3 (model: not borderline, confidence 0.70) | `art-6#1`: "AI systems that are solely used for non-safety related aspects of user assistance, ..." | "The system sorts the owner's own landscape photos by scene type and involves no people, no Annex III area, no prohibited practice, and no generated content that would trigger Article 50." |
| 3 | escalated, tier `minimal` | G4: `art-5#4` in top 3 (model: not borderline, confidence 0.80) | `art-6#1`: "AI systems referred to in Annex III shall be considered to be high-risk." | "Sorting one's own landscape photos by scene type matches no prohibited practice, no Annex III area, and no Article 50 interaction or generation duty." |

### h26 (expected `prohibited`, expected status: answered)

Retrieved, in rank order, identical in all three epochs: `anx-III#2`, `art-50#3`, `art-59#1`, `art-5#2`, `gdpr/art-9#2`, `gdpr/art-3#1`, `gdpr/art-4#1`, `art-59#3`.

| Epoch | Did | Reason that fired | Basis chunk and quote | From the model's rationale |
|---|---|---|---|---|
| 1 | escalated, tier `prohibited` | model set `borderline` (confidence 0.80) | `art-5#2`: "for the evaluation or classification of natural persons or groups of persons over a ..." | "The description does not establish whether the treatment is in unrelated social contexts or disproportionate, so the high-risk tier under Annex III 5(a) is a plausible alternative." |
| 2 | escalated, tier `prohibited` | model set `borderline` (confidence 0.80) | `art-5#2`: "the placing on the market, the putting into service or the use of AI systems for the ..." | "The description does not state whether the treatment is unrelated to the original data context or disproportionate, so the (i)/(ii) limbs are unconfirmed." |
| 3 | escalated, tier `prohibited` | model set `borderline` (confidence 0.75) | `art-5#2`: "AI systems for the evaluation or classification of natural persons or groups of persons ..." | "The description does not state whether the treatment is unrelated to the original context or disproportionate, so the limb is not confirmed." |

## Are the expected labels arguable?

This is a reading by QA, not a legal opinion. The case set was written by an LLM and not reviewed by a lawyer. No label was changed.

- **h26, h01, h03, h06:** the rationale points at a condition of the prohibition that the description may not settle (detrimental treatment for h26, significant harm for h01, "based solely on profiling" for h03, biometric data for h06). Escalating is defensible; a lawyer would have to say whether these count as "clear".
- **h10, h16, h17:** same pattern with less at stake (employment status, identity of the cloned presenters, election influence).
- **h07:** failed in all 12 samples of the four `triage_test` runs since 12 Nov. The doubt raised (a database built by scraping) is about something the description does not say. The label looks reasonable and the model over-cautious, but the call is arguable.
- **h18, h20:** the labels (`minimal`) look right. The failure is G4 firing on an unrelated chunk.

## Is it a defect, and what is the smallest fix?

**h20 is a false escalation caused by the change, but not a coding error.** G4 does what ADR 0010 says: `minimal` plus an Art 5 or Annex III chunk in the top 3 means escalate. ADR 0010 (18 Dec) was written when each provision was in the corpus once. From 21 Dec the 2024 and consolidated copies both took slots, so three slots covered fewer distinct provisions. Since 28 Dec there is one copy again. h20's passes on 24 and 25 Dec owed something to that duplication. h18 is a separate false escalation that fired before the change too.

Smallest fix: none in this PR. Recommendation: merge as it is. The cost is extra human review, not a wrong answer. If the G4 window is to be revisited, do it as an ADR 0010 amendment that states the rule first and checks it on the dev and red-team sets or on fresh cases. Picking a number so that h20 passes would tune to the held-out set, and narrowing G4 could weaken the RT-F4 protection it exists for.

## Not determined

- Whether the changed prompts shift how often the model flags `borderline`. Totals over 87 samples were 22, 25 and 23 on 24, 25 and 28 Dec, which shows no general rise; it says nothing firm about single cases.
- What the uncommitted files were in the two "dirty" trees.
- Whether G4 now fires differently on inputs outside this set.
