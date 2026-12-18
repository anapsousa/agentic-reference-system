"""python -m triage "<system description>" [--llm claude] [--model haiku] [--retriever bm25|hybrid]

Prints the answer and writes the node trace (JSON) with --trace. Live use runs `claude -p`
on the subscription; token usage is printed to stderr."""
import argparse
import json
import subprocess
import sys
from pathlib import Path

from aiact_rag.index import DEFAULT_MODEL, VectorIndex, fastembed_fns
from aiact_rag.ingest import corpus_pin, load_verified
from aiact_rag.retrieve import Retriever

from .audit import AuditLog, new_case_id
from .graph import build_graph, run_case
from .llm import ClaudeCLI
from .oversight import Oversight

ROOT = Path(__file__).resolve().parents[2]


def _code_version() -> str:
    """Commit the agent code was run from, so an audit record can be tied to the exact code."""
    try:
        return subprocess.run(["git", "rev-parse", "--short=12", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("description")
    ap.add_argument("--model", default="haiku")
    ap.add_argument("--retriever", choices=("bm25", "hybrid"), default="hybrid")
    ap.add_argument("--cache", default=None, help="fastembed model cache dir")
    ap.add_argument("--trace", default=None, help="write the full final state as JSON")
    ap.add_argument("--audit", default=None, help="append this triage to a hash-chained audit log (ADR 0011)")
    a = ap.parse_args()
    chunks = load_verified(ROOT / "data" / "processed" / "chunks.jsonl")
    vindex = None
    if a.retriever == "hybrid":
        _, query = fastembed_fns(DEFAULT_MODEL, a.cache)
        vindex = VectorIndex.load(chunks, ROOT / "data" / "index", query)  # build: python eval/run.py --build
    llm = ClaudeCLI(model=a.model)
    case_id = new_case_id()
    state = run_case(build_graph(chunks, Retriever(chunks, vindex), llm, mode=a.retriever), a.description, case_id)
    print(state["answer"])
    if a.audit:
        record = Oversight(AuditLog(a.audit)).submit(state, a.description, corpus_sha256=corpus_pin(chunks)["sha256"], model=a.model,
                                                     code_version=_code_version(), case_id=case_id)
        print(f"\naudit: case {case_id} written as record {record['seq']} of {a.audit}", file=sys.stderr)
    print(f"\nstatus={state['status']} usage={json.dumps(llm.usage)}", file=sys.stderr)
    if a.trace:
        Path(a.trace).write_text(json.dumps({**state, "usage": llm.usage}, indent=1))


main()
