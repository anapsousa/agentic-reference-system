# ADR 0013: the AI Act after the Digital Omnibus on AI, added beside the 2024 text

Status: proposed (21 Dec 2026, draft PR)

Context. Regulation (EU) 2026/1744 (Digital Omnibus on AI, 8 July 2026, OJ L 24.7.2026) amends the AI Act. It enters into force on the third day after publication, which is 27 July 2026. It moves the high-risk application dates (Article 113: 2 December 2027 for Annex III systems, 2 August 2028 for Annex I products), rewrites Article 4 (AI literacy), inserts Article 4a (special-category data for bias detection) and Articles 60a and 75a to 75d, deletes Annex I Section A point 1 (machinery) and adds it to Section B. The corpus held only the 2024 text.

Decision.
1. Two new sources next to the old ones, all in `DOCS`: `ai-act-consolidated` (EUR-Lex consolidated text 02024R1689-20260727, the law as it stands) and `ai-act-omnibus` (32026R1744, the amending act, whose recitals give the reasons). `ai-act` stays the text as adopted in 2024, byte for byte and chunk for chunk, so every existing id, gold unit, test-set case and pinned chunk keeps its meaning. The consolidated text has no recitals; recitals still come from `ai-act` and `ai-act-omnibus`.
2. `data/raw/sources.pin.json` records CELEX, date, URL, fetch date and sha256 of each raw file. `ingest` refuses to build, and `--verify` refuses to pass, if a raw file differs. The chunk pin (ADR 0009) still pins the parsed chunks; the two pins cover the two steps.
3. The parser learned the consolidated layout: paragraphs that are bare text in a div, numbers and list letters outside any `<p>`, and the `▼B`/`▼M1`/`►M1`/`◄` amendment markers (dropped). The omnibus stops at its closing formula so signatures and footnotes are not chunks. None of this changes a 2024 or GDPR chunk (checked: the diff of `chunks.jsonl` has no removed lines).
4. The Inspect citation parser accepts the new document ids.

Not decided here. Which text the triage agent should retrieve and cite. Today every chunk is searchable, so a question can retrieve both `ai-act/art-113` and `ai-act-consolidated/art-113`, which differ on the dates. Options: filter retrieval to the consolidated text plus the 2024 recitals, or keep both and label them. That changes agent behaviour and needs a new P3 eval run, which is why this PR changes the corpus only.

Consequences. Retrieval metrics (reports/retrieval-eval.*) were measured on 775 chunks and will move with 1,174, because near-duplicate chunks now compete for the top k. Gold units are unchanged and all still resolve. Cases whose right answer depends on amended text may now differ: gold q22 (Article 4), q23 (Article 113), q05 and q06 (Article 6, Annex III), q10 (Article 10, Article 4a); triage_test_v2 cases on Annex I products (v01, v02 machinery). Nothing was regenerated.
