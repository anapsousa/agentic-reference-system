import json
from pathlib import Path

import pytest

from aiact_rag.ingest import load

ROOT = Path(__file__).resolve().parents[1]
CHUNKS = load(ROOT / "data" / "processed" / "chunks.jsonl")
BY_ID = {c["id"]: c for c in CHUNKS}
UNITS = {}
for c in CHUNKS:
    UNITS.setdefault(c["unit"], []).append(c)


def test_counts_match_the_official_texts():
    n = lambda doc, kind: len([u for u in UNITS if u.startswith(f"{doc}/{kind}-")])
    assert n("ai-act", "art") == 113
    assert n("ai-act", "rct") == 180
    assert n("ai-act", "anx") == 13
    assert n("gdpr", "art") == 99
    assert n("gdpr", "rct") == 173


def test_ids_unique_and_parts_consistent():
    assert len(BY_ID) == len(CHUNKS)
    for u, cs in UNITS.items():
        assert [c["part"] for c in cs] == list(range(1, len(cs) + 1))
        assert all(c["parts"] == len(cs) for c in cs)


def test_no_empty_and_bounded_chunks():
    assert all(len(c["text"]) > 20 for c in CHUNKS)
    # one paragraph may exceed MAX_CHARS, but nothing is wildly large
    assert max(len(c["text"]) for c in CHUNKS) < 7000  # the longest is a single omnibus recital (2026/1744 rct-12)


def test_known_article_content():
    t = " ".join(c["text"] for c in UNITS["gdpr/art-33"])
    assert "72 hours" in t
    assert UNITS["ai-act/art-6"][0]["label"].startswith("Article 6 - Classification rules")
    assert "social behaviour" in " ".join(c["text"] for c in UNITS["ai-act/art-5"])


def test_no_oj_footnotes_or_signature():
    import re
    for c in CHUNKS:
        assert not c["text"].startswith("Done at ")
        assert not any(re.match(r"^\(\d+\) .*\(OJ L", ln) for ln in c["text"].split("\n"))


# --- AI Act as it stands from 27 July 2026 (Digital Omnibus on AI, Regulation (EU) 2026/1744) ---------------

def test_consolidated_and_omnibus_are_ingested():
    n = lambda doc, kind: len([u for u in UNITS if u.startswith(f"{doc}/{kind}-")])
    assert n("ai-act-consolidated", "art") == 119 and n("ai-act-consolidated", "anx") == 14
    assert n("ai-act-omnibus", "art") == 4 and n("ai-act-omnibus", "rct") == 47
    assert n("ai-act", "art") == 113 and n("ai-act", "anx") == 13     # as-adopted text is untouched


def test_consolidated_carries_the_amendments_and_no_markers():
    import re
    assert "ai-act-consolidated/art-4a" in UNITS and "ai-act/art-4a" not in UNITS      # inserted by M1
    t = " ".join(c["text"] for c in UNITS["ai-act-consolidated/art-4a"])
    assert "bias detection and correction" in t and t.startswith("1. ")
    assert "special categories of personal data" in t and "(a) the bias detection" in t
    for c in CHUNKS:
        assert not re.search("[▼►◄]", c["text"]), c["id"]
    assert "2 December 2027" in " ".join(c["text"] for c in UNITS["ai-act-consolidated/art-113"])
    art4 = " ".join(c["text"] for c in UNITS["ai-act-omnibus/art-4"])
    assert "third day following that of its publication" in art4
    assert "ISSN" not in art4 and "METSOLA" not in art4                      # OJ footer is cut
    assert "27 July 2026" in " ".join(c["text"] for c in UNITS["ai-act-consolidated/art-113"])


def test_source_pin_matches_the_raw_files():
    from aiact_rag.ingest import DOCS, verify_sources
    pin = verify_sources(ROOT / "data" / "raw")
    assert set(pin["sources"]) == set(DOCS)
    assert pin["sources"]["ai-act-omnibus"]["celex"] == "32026R1744"
    assert pin["sources"]["ai-act-omnibus"]["sha256"].startswith("ca3a95d0")
    assert pin["sources"]["ai-act-consolidated"]["celex"] == "02024R1689-20260727"
    assert pin["sources"]["ai-act-consolidated"]["date"] == "2026-07-27"
    assert pin["sources"]["ai-act-consolidated"]["sha256"].startswith("b811298e")


def test_source_pin_rejects_a_changed_raw_file(tmp_path):
    import shutil
    from aiact_rag.ingest import DOCS, SOURCES_PIN_NAME, SourceIntegrityError, verify_sources
    raw = ROOT / "data" / "raw"
    for m in DOCS.values():
        shutil.copy(raw / m["file"], tmp_path / m["file"])
    shutil.copy(raw / SOURCES_PIN_NAME, tmp_path / SOURCES_PIN_NAME)
    verify_sources(tmp_path)
    (tmp_path / DOCS["ai-act-omnibus"]["file"]).write_bytes(b"tampered")
    with pytest.raises(SourceIntegrityError, match="ai-act-omnibus"):
        verify_sources(tmp_path)
