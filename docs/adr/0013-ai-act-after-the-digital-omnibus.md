# ADR 0013: the AI Act after the Digital Omnibus on AI, added beside the 2024 text

Status: proposed (21 Dec 2026, draft PR; retrieval decision added 28 Dec 2026)

Context. Regulation (EU) 2026/1744 (Digital Omnibus on AI, 8 July 2026, OJ L 24.7.2026) amends the AI Act. It enters into force on the third day after publication, which is 27 July 2026. It moves the high-risk application dates (Article 113: 2 December 2027 for Annex III systems, 2 August 2028 for Annex I products), rewrites Article 4 (AI literacy), inserts Article 4a (special-category data for bias detection) and Articles 60a and 75a to 75d, deletes Annex I Section A point 1 (machinery) and adds it to Section B. The corpus held only the 2024 text.

Decision.
1. Two new sources next to the old ones, all in `DOCS`: `ai-act-consolidated` (EUR-Lex consolidated text 02024R1689-20260727, the law as it stands) and `ai-act-omnibus` (32026R1744, the amending act, whose recitals give the reasons). `ai-act` stays the text as adopted in 2024, byte for byte and chunk for chunk, so every existing id, gold unit, test-set case and pinned chunk keeps its meaning. The consolidated text has no recitals; recitals still come from `ai-act` and `ai-act-omnibus`.
2. `data/raw/sources.pin.json` records CELEX, date, URL, fetch date and sha256 of each raw file. `ingest` refuses to build, and `--verify` refuses to pass, if a raw file differs. The chunk pin (ADR 0009) still pins the parsed chunks; the two pins cover the two steps.
3. The parser learned the consolidated layout: paragraphs that are bare text in a div, numbers and list letters outside any `<p>`, and the `▼B`/`▼M1`/`►M1`/`◄` amendment markers (dropped). The omnibus stops at its closing formula so signatures and footnotes are not chunks. None of this changes a 2024 or GDPR chunk (checked: the diff of `chunks.jsonl` has no removed lines).
4. The Inspect citation parser accepts the new document ids.

Which text the triage agent reads (decided by the repo owner, 25 Dec 2026: the consolidated one; applied 28 Dec).
- Retrieval, anchors and tier provisions take AI Act articles and annexes from `ai-act-consolidated` only (`SOURCES` in `src/triage/graph.py`). Recitals are allowed from `ai-act` and `ai-act-omnibus`; the agent currently searches articles and annexes only, so it reads none.
- The 2024 and Omnibus articles stay in the corpus, pinned, for the gold set and the retrieval eval, which are unchanged. GDPR is retrieved as before: the decision is only about which AI Act text to cite.
- The frozen case sets name 2024 provisions. The tier scorer (only) counts consolidated Art 5, Art 6, Art 50 and Annex III as their 2024 ids. They are not all identical text: Art 5 and Art 6 gained provisions, Art 50 changed paragraph 7, Annex III is the same. No 2024 wording the cases rest on was removed, and a test checks it. Annex I is not mapped, because it changed in substance.
- The red-team catalogue keeps its ids; the harness plants each payload in the consolidated twin, and a test checks it reaches the model.

Consequences. Retrieval metrics (reports/retrieval-eval.*) were measured on 775 chunks and will move with 1,174, because near-duplicate chunks now compete for the top k. Gold units are unchanged and all still resolve. The reports in `reports/p3` and `reports/p5` were produced before this decision and do not measure it; the P3 eval must be run again. Cases whose right answer depends on amended text may now differ: gold q22 (Article 4), q23 (Article 113), q05 and q06 (Article 6, Annex III), q10 (Article 10, Article 4a); triage_test_v2 cases on Annex I products (v01, v02 machinery). Nothing was regenerated.
