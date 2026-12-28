"""Parse the EUR-Lex HTML of the AI Act (as adopted, consolidated to 27 July 2026, and the amending
Digital Omnibus on AI) and the GDPR into citable chunks.

One chunk is a whole article, recital or annex, or, when longer than
MAX_CHARS, consecutive paragraphs of it. Every chunk carries a stable id of
the form ``<doc>/<kind>-<n>#<part>`` (e.g. ``ai-act/art-6#1``) and the
article-level ``unit`` (``ai-act/art-6``), which is what citations resolve to.
"""
from __future__ import annotations

import hashlib
import json
import re
from html.parser import HTMLParser
from pathlib import Path

MAX_CHARS = 1800
DOCS = {
    "ai-act": {"file": "ai-act.html", "title": "Regulation (EU) 2024/1689 (AI Act)"},
    "gdpr": {"file": "gdpr.html", "title": "Regulation (EU) 2016/679 (GDPR)"},
    # Law as it stands from 27 July 2026: the AI Act consolidated with the Digital Omnibus on AI (marker M1),
    # and the amending regulation itself (its recitals say why, its articles say what changed and when).
    # "ai-act" stays the text as adopted in 2024 so existing ids, gold and pins keep their meaning.
    "ai-act-consolidated": {"file": "ai-act-consolidated-20260727.html",
                            "title": "Regulation (EU) 2024/1689 (AI Act), consolidated to 27 July 2026"},
    "ai-act-omnibus": {"file": "ai-act-omnibus-2026-1744.html",
                       "title": "Regulation (EU) 2026/1744 (Digital Omnibus on AI)", "end_at_fnp": True},
}
SOURCES_PIN_NAME = "sources.pin.json"
# Consolidated EUR-Lex texts carry amendment markers as paragraphs of their own: "▼B" (original text),
# "▼M1" / "►M1" / "◄" (amended text), optionally followed by a row of dashes where text was deleted.
_AMEND_MARK = re.compile(r"^[▼►◄]\s*[BM]?\d*\s*[—-]*$")
# Top-level structural markers; a unit runs from its marker to the next one.
_MARK = re.compile(r'<div[^>]*\bid="((?:art|rct|anx|cpt|enc)_[A-Za-z0-9]+)"')
# "fnp" is the final part of an Official Journal act (closing formula, signatures, footnotes, ELI/ISSN lines).
# Docs with "end_at_fnp" stop their last unit there; the 2024/2016 docs keep their pinned chunk text as it was.
_FNP = re.compile(r'<div[^>]*\bid="fnp_[A-Za-z0-9]+"')
_UNIT = re.compile(r"^(art|rct|anx)_([A-Za-z0-9]+)$")


class _Text(HTMLParser):
    """Collect paragraph texts; a bare list marker like '(a)' joins the next one.

    Two EUR-Lex layouts are read: the as-adopted one (every paragraph is a <p>) and the consolidated one,
    where a paragraph may be bare text in <div class="norm inline-element"> and its number or list letter
    sits in <span class="no-parag"> or <div class="list grid-list-column-1"> outside any <p>."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.paras: list[str] = []
        self._buf: list[str] | None = None     # inside a <p>
        self._mbuf: list[str] | None = None    # inside a number / list-letter span or div
        self._loose: list[str] = []            # bare text of an inline-element div
        self._divs: list[str] = []             # per open <div>: "inline", "list" or ""
        self._mspan = False
        self._pending = ""

    @staticmethod
    def _norm(parts) -> str:
        return re.sub(r"\s+", " ", "".join(parts).replace("\xa0", " ")).strip()

    def _flush_loose(self) -> None:
        t, self._loose = self._norm(self._loose), []
        if t:
            self._emit(t)

    def _emit(self, t: str) -> None:
        if _AMEND_MARK.match(t):
            return
        if re.fullmatch(r"\(?[0-9a-zA-Z]{1,5}[.)]", t) or re.fullmatch(r"\([0-9a-zA-Z]{1,5}\)", t):
            self._pending = (self._pending + " " + t).strip()
            return
        self.paras.append((self._pending + " " + t).strip())
        self._pending = ""

    def handle_starttag(self, tag, attrs):
        cls = (dict(attrs).get("class") or "").split()
        if tag == "p":
            self._flush_loose()
            self._buf = []
        elif tag == "div":
            self._flush_loose()
            kind = ("list" if "grid-list-column-1" in cls
                    else "inline" if "inline-element" in cls or "list" in cls else "")
            self._divs.append(kind)
            if kind == "list" and self._buf is None:
                self._mbuf = []
        elif tag == "span" and "no-parag" in cls and self._buf is None:
            self._flush_loose()
            self._mbuf, self._mspan = [], True

    def handle_data(self, data):
        if self._buf is not None:
            self._buf.append(data)
        elif self._mbuf is not None:
            self._mbuf.append(data)
        elif "inline" in self._divs:
            self._loose.append(data)

    def _end_marker(self) -> None:
        t, self._mbuf = self._norm(self._mbuf or []), None
        if t:
            self._pending = (self._pending + " " + t).strip()

    def handle_endtag(self, tag):
        if tag == "p" and self._buf is not None:
            t, self._buf = self._norm(self._buf), None
            if t:
                self._emit(t)
        elif tag == "span" and self._mspan:
            self._mspan = False
            self._end_marker()
        elif tag == "div":
            self._flush_loose()
            if self._divs and self._divs.pop() == "list" and self._mbuf is not None:
                self._end_marker()


def _paras(fragment: str) -> list[str]:
    p = _Text()
    p.feed(fragment)
    return p.paras


def _split(paras: list[str], head: str) -> list[str]:
    """Group paragraphs into parts of at most MAX_CHARS (a long paragraph stays whole)."""
    parts, cur = [], []
    size = 0
    for para in paras:
        if cur and size + len(para) > MAX_CHARS:
            parts.append(cur)
            cur, size = [], 0
        cur.append(para)
        size += len(para) + 1
    if cur:
        parts.append(cur)
    return ["\n".join(p) for p in parts]


def parse_doc(doc: str, html: str) -> list[dict]:
    if DOCS.get(doc, {}).get("end_at_fnp") and (m := _FNP.search(html)):
        html = html[:m.start()]
    marks = [(m.start(), m.group(1)) for m in _MARK.finditer(html)]
    chunks: list[dict] = []
    for i, (pos, mid) in enumerate(marks):
        um = _UNIT.match(mid)
        if not um:
            continue
        kind, num = um.groups()
        end = marks[i + 1][0] if i + 1 < len(marks) else len(html)
        paras = _paras(html[pos:end])
        if not paras:
            continue
        # drop the trailing signature block of the regulation
        paras = [
            p for p in paras
            if not p.startswith(("Done at ", "For the European Parliament"))
            and not re.match(r"^\(\d+\) .*\(OJ L", p)  # OJ footnotes
        ]
        if kind == "art":
            # paras[0] = 'Article N', paras[1] = title
            title = paras[1] if len(paras) > 1 else ""
            body = paras[2:]
            label = f"Article {num} - {title}"
        elif kind == "anx":
            title = paras[1] if len(paras) > 1 else ""
            body = paras[2:] if len(paras) > 2 else paras[1:]
            label = f"Annex {num} - {title}".rstrip(" -")
        else:
            body = paras
            label = f"Recital {num}"
        if kind == "rct":
            body = [re.sub(r"^\(\d+\)\s*", "", b, count=1) for b in body]
        unit = f"{doc}/{kind}-{num}"
        texts = _split(body, label) or [""]
        for n, t in enumerate(texts, 1):
            chunks.append({
                "id": f"{unit}#{n}",
                "unit": unit,
                "doc": doc,
                "kind": kind,
                "label": label,
                "part": n,
                "parts": len(texts),
                "text": t,
            })
    return chunks


class SourceIntegrityError(RuntimeError):
    """A file in data/raw is not the one recorded in sources.pin.json."""


def verify_sources(raw_dir: Path, pin_path: Path | None = None) -> dict:
    """Check every raw file against data/raw/sources.pin.json (CELEX, date, url, sha256) and return the pin.
    The chunk pin proves the chunks are the pinned ones; this proves the raw bytes they come from are."""
    pin_file = pin_path or raw_dir / SOURCES_PIN_NAME
    pin = json.loads(pin_file.read_text(encoding="utf-8"))
    bad = []
    for doc, meta in DOCS.items():
        rec = pin["sources"].get(doc)
        if rec is None or rec["file"] != meta["file"]:
            bad.append(f"{doc}: not in {SOURCES_PIN_NAME}")
        elif hashlib.sha256((raw_dir / meta["file"]).read_bytes()).hexdigest() != rec["sha256"]:
            bad.append(f"{doc}: {meta['file']} sha256 differs from the pin")
    if bad:
        raise SourceIntegrityError("; ".join(bad))
    return pin


def build(raw_dir: Path, out: Path) -> list[dict]:
    verify_sources(raw_dir)
    allc: list[dict] = []
    for doc, meta in DOCS.items():
        html = (raw_dir / meta["file"]).read_text(encoding="utf-8")
        allc += parse_doc(doc, html)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as f:
        for c in allc:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")
    return allc


def load(path: Path) -> list[dict]:
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


# --- Corpus integrity (P5, guardrail G2, ADR 0009) -------------------------------------------------
# The verifier proves "the quote is in the chunk", not "the chunk is the Regulation". A planted or
# edited chunk is retrieved, quoted and verifies (finding RT-F2). The pin is the sha256 of every
# chunk (id, kind, label and text) plus one over the whole list, kept in git beside the chunks;
# a changed, added or missing chunk stops the process before any model is called.
PIN_NAME = "chunks.pin.json"


class CorpusIntegrityError(RuntimeError):
    """The loaded corpus is not the pinned one."""


def _chunk_sha(c: dict) -> str:
    return hashlib.sha256(json.dumps({k: c.get(k) for k in ("id", "unit", "doc", "kind", "label", "part", "parts", "text")},
                                     sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def corpus_pin(chunks: list[dict]) -> dict:
    lines = [f"{c['id']}:{_chunk_sha(c)}" for c in chunks]        # a list, not a dict: a duplicate id must change the hash
    whole = hashlib.sha256("\n".join(lines).encode()).hexdigest()
    return {"algorithm": "sha256 over id/unit/doc/kind/label/part/parts/text per chunk; whole = sha256 of the ordered id:hash lines",
            "n_chunks": len(lines), "sha256": whole, "chunks": {c["id"]: _chunk_sha(c) for c in chunks}}


def verify_corpus(chunks: list[dict], pin: dict) -> None:
    """Raise CorpusIntegrityError, naming what differs, unless `chunks` is exactly the pinned corpus
    (same chunks, same text, same order)."""
    got = corpus_pin(chunks)
    if got["sha256"] == pin.get("sha256") and got["n_chunks"] == pin.get("n_chunks"):
        return
    want = pin.get("chunks", {})
    added = sorted(set(got["chunks"]) - set(want))
    removed = sorted(set(want) - set(got["chunks"]))
    changed = sorted(i for i in set(got["chunks"]) & set(want) if got["chunks"][i] != want[i])
    ids = [c["id"] for c in chunks]
    dup = sorted({i for i in ids if ids.count(i) > 1})            # a forged chunk reusing a real id would shadow it in every by-id lookup
    detail = "; ".join(f"{k}: {', '.join(v[:5])}{' ...' if len(v) > 5 else ''}" for k, v in
                       (("added", added), ("removed", removed), ("modified", changed), ("duplicate ids", dup)) if v) or "same chunks, different order"
    raise CorpusIntegrityError(f"corpus does not match {PIN_NAME} ({detail}); refusing to start")


def load_verified(path: Path, pin_path: Path | None = None) -> list[dict]:
    """`load`, then refuse unless the corpus matches the committed pin. Every entry point that serves a
    user (CLI, Inspect task, CrewAI worker, red-team run) uses this; `load` stays for tools and tests."""
    pin_file = pin_path or path.with_name(PIN_NAME)
    if not pin_file.exists():
        raise CorpusIntegrityError(f"no corpus pin at {pin_file}; create it with `python -m aiact_rag.ingest --write-pin`")
    chunks = load(path)
    verify_corpus(chunks, json.loads(pin_file.read_text(encoding="utf-8")))
    return chunks


def embed_text(c: dict) -> str:
    """What is embedded and BM25-indexed: the label plus the text."""
    return f"{c['label']}\n{c['text']}"


if __name__ == "__main__":
    import argparse
    from collections import Counter

    ap = argparse.ArgumentParser(description="Rebuild the chunks from data/raw, or check/write the corpus pin.")
    ap.add_argument("--verify", action="store_true", help="check chunks.jsonl against the pin and against a fresh parse of data/raw")
    ap.add_argument("--write-pin", action="store_true", help="(re)write the pin from the current chunks.jsonl: a reviewed change, commit the diff")
    a = ap.parse_args()
    root = Path(__file__).resolve().parents[2]
    out, raw = root / "data" / "processed" / "chunks.jsonl", root / "data" / "raw"
    pin_file = out.with_name(PIN_NAME)
    if a.write_pin:
        pin_file.write_text(json.dumps(corpus_pin(load(out)), indent=0, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"wrote {pin_file} ({len(load(out))} chunks)")
    elif a.verify:
        load_verified(out)
        verify_sources(raw)
        fresh = [c for doc, meta in DOCS.items() for c in parse_doc(doc, (raw / meta["file"]).read_text(encoding="utf-8"))]
        verify_corpus(fresh, json.loads(pin_file.read_text(encoding="utf-8")))
        print(f"ok: {len(fresh)} chunks match the pin, and a fresh parse of data/raw (whose files match sources.pin.json) reproduces them")
    else:
        cs = build(raw, out)
        print(Counter((c["doc"], c["kind"]) for c in cs), len(cs), "chunks")
        print(f"pin not updated; run with --write-pin after reviewing the change to {out.name}")
