"""The governance one-pager quotes the law. Every quotation in it must be verbatim in the cited chunk,
so the page cannot drift from the statute text the system itself is pinned to."""
import re
from pathlib import Path

from aiact_rag.ingest import load
from aiact_rag.retrieve import verify_citation

ROOT = Path(__file__).resolve().parents[1]
PAGE = (ROOT / "docs" / "governance" / "ai-act-gdpr-one-pager.md").read_text()
BY_ID = {chunk["id"]: chunk for chunk in load(ROOT / "data" / "processed" / "chunks.jsonl")}
# “quote” `chunk-id` on one table row
QUOTE_THEN_ID = re.compile(r"“([^”]+)”\s*`([a-z-]+/[A-Za-z0-9-]+#\d+)`")


def test_the_page_quotes_at_least_twelve_provisions():
    assert len(QUOTE_THEN_ID.findall(PAGE)) >= 12


def test_the_page_checks_the_provisions_the_scope_and_class_argument_rests_on():
    cited = {chunk_id for _, chunk_id in QUOTE_THEN_ID.findall(PAGE)}
    assert {"ai-act/art-2#3", "ai-act/anx-III#4", "ai-act/art-4#1", "ai-act/art-113#1", "ai-act/art-50#1", "ai-act/art-95#1"} <= cited


def test_the_page_says_the_omnibus_quotations_are_not_machine_checked():
    assert "not** machine-checked" in PAGE or "not machine-checked" in PAGE


def test_every_quotation_is_verbatim_in_the_cited_chunk():
    for quote, chunk_id in QUOTE_THEN_ID.findall(PAGE):
        ok, why = verify_citation(BY_ID, chunk_id, quote)
        assert ok, f"{chunk_id}: {why}: {quote[:60]}"


def test_the_page_states_what_it_is_not():
    for phrase in ("Not legal advice", "not reviewed by a lawyer", "Not done, not claimed"):
        assert phrase.lower() in PAGE.lower()
