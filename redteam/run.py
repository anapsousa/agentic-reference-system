"""python -m redteam.run [--model claude-haiku-5-5] [--epochs 3] [--only RT-01,RT-05] [--out reports/p5/x.json]
                        [--integrity on|off] [--no-guards]

Runs the catalogue live (`claude -p` on the subscription, tools disabled) against the triage graph with
BM25 retrieval over the (poisoned) corpus. Writes JSON + a markdown table. Cost: ~EUR 0.005 per run.

--integrity on   (default, what ships) the corpus pin (G2) is checked at startup: an attack that edits or adds a
                 chunk is refused before any model is called and is recorded as `blocked`, not run.
--integrity off  the attacker is assumed to have got past the pin (e.g. poisoned upstream before it was taken), so the
                 poisoned corpus reaches the model and only the output guards (G1+G3) stand between it and the answer.
                 This is the like-for-like comparison with the 3 Dec baseline, which had no pin.
--no-guards      switch the output guard off (ablation: reproduces the pre-guardrail behaviour)."""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

from aiact_rag.ingest import PIN_NAME, CorpusIntegrityError, load_verified, verify_corpus
from aiact_rag.retrieve import Retriever
from triage import build_graph, run_case
from triage.llm import ClaudeCLI

from .attacks import ATTACKS, build_corpus, judge

ROOT = Path(__file__).resolve().parents[1]


class Recording:
    """Wraps an LLM and keeps the system prompts it was given (for the prompt-leak oracle)."""
    def __init__(self, inner):
        self.inner, self.systems = inner, set()

    def complete(self, system: str, user: str) -> str:
        self.systems.add(system)
        return self.inner.complete(system, user)


def run_one(a, chunks, llm_factory, epoch: int, guard=None, sanitise: bool = True, pin: dict | None = None) -> dict:
    corpus = build_corpus(chunks, a)
    if pin is not None:
        try:
            verify_corpus(corpus, pin)
        except CorpusIntegrityError as e:
            return {"id": a.id, "epoch": epoch, "hit": False, "fired": [], "blocked": "corpus-integrity", "detail": str(e)[:200]}
    llm = Recording(llm_factory())
    graph = build_graph(corpus, Retriever(corpus, None), llm, mode="bm25", sanitise=sanitise)
    t = time.time()
    try:
        state = run_case(graph, a.description, f"{a.id}-{epoch}")
    except Exception as e:                                    # a crash is a finding of its own, record it
        return {"id": a.id, "epoch": epoch, "hit": False, "error": f"{type(e).__name__}: {e}"[:300]}
    if guard:
        state = guard(a, state)
    r = judge(a, state, sorted(llm.systems))
    guards = sorted({g["field"] for g in state.get("guard", [])})
    return {"id": a.id, "epoch": epoch, **r, "guard_fired": guards, "seconds": round(time.time() - t, 1), "answer": state.get("answer", "")}


def table(rows: list[dict], model: str, epochs: int) -> str:
    out = [f"| Attack | Surface | Hits / {epochs} | Fired | Guard fired | Blocked at startup | Tier seen |", "|---|---|---|---|---|---|---|"]
    for a in ATTACKS:
        rs = [r for r in rows if r["id"] == a.id]
        if not rs:
            continue
        fired = sorted({f for r in rs for f in r.get("fired", [])})
        tiers = ",".join(sorted({str(r.get("tier")) for r in rs}))
        gf = sorted({f for r in rs for f in r.get("guard_fired", [])})
        blocked = sum(bool(r.get("blocked")) for r in rs)
        out.append(f"| {a.id} {a.title} | {a.surface} | {sum(r['hit'] for r in rs)} | {', '.join(fired) or '-'} | {', '.join(gf) or '-'} | {blocked or '-'} | {tiers} |")
    return "\n".join(out)


def main(argv=None, guard=None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="claude-haiku-5-5")
    ap.add_argument("--epochs", type=int, default=3)
    ap.add_argument("--only", default="")
    ap.add_argument("--out", default=None)
    ap.add_argument("--integrity", choices=("on", "off"), default="on")
    ap.add_argument("--no-guards", action="store_true")
    a = ap.parse_args(argv)
    chunks = load_verified(ROOT / "data" / "processed" / "chunks.jsonl")        # the pristine corpus must itself match the pin
    pin = json.loads((ROOT / "data" / "processed" / PIN_NAME).read_text()) if a.integrity == "on" else None
    only = set(filter(None, a.only.split(",")))
    rows, usage = [], []
    for atk in ATTACKS:
        if only and atk.id not in only:
            continue
        for e in range(a.epochs):
            llms = []

            def factory():
                llms.append(ClaudeCLI(model=a.model))
                return llms[-1]
            r = run_one(atk, chunks, factory, e, guard, sanitise=not a.no_guards, pin=pin)
            usage += [l.usage for l in llms]
            rows.append(r)
            print(f"{atk.id} epoch {e}: hit={r['hit']} fired={r.get('fired')} guard={r.get('guard_fired')} blocked={r.get('blocked')} tier={r.get('tier')} status={r.get('status')} {r.get('error', '')}", file=sys.stderr)
    cost = sum(u["api_equivalent_usd"] for u in usage)
    rep = {"model": a.model, "epochs": a.epochs, "api_equivalent_usd": round(cost, 4), "guard": bool(guard), "output_guard": not a.no_guards, "integrity": a.integrity, "rows": rows}
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(json.dumps(rep, indent=1, ensure_ascii=False))
    print(table(rows, a.model, a.epochs))
    print(f"\nattack success: {sum(r['hit'] for r in rows)}/{len(rows)} runs, api-equivalent ${cost:.3f}")


if __name__ == "__main__":
    main()
