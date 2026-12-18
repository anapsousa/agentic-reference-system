"""python -m triage.oversight_cli --audit LOG {pending | verify | review CASE ... | release CASE --trace FILE}

The reviewer's side of the oversight gate (ADR 0011). `release` needs the trace file written by
`python -m triage ... --trace`, because the audit log stores only the answer's hash, not its text."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .audit import AuditLog
from .oversight import DECISIONS, Oversight, OversightError


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="triage.oversight_cli")
    parser.add_argument("--audit", required=True, help="path of the audit log")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("pending", help="escalated cases with no decision")
    verify = commands.add_parser("verify", help="check the hash chain")
    verify.add_argument("--head", default=None, help="a head hash recorded elsewhere, to detect a cut-off tail")
    review = commands.add_parser("review", help="record the human decision on an escalated case")
    review.add_argument("case_id")
    review.add_argument("--reviewer", required=True)
    review.add_argument("--decision", required=True, choices=DECISIONS)
    review.add_argument("--note", required=True)
    review.add_argument("--final-tier", default=None)
    release = commands.add_parser("release", help="print the answer if the gate allows it")
    release.add_argument("case_id")
    release.add_argument("--trace", required=True, help="the --trace file written when the case was triaged")
    args = parser.parse_args(argv)

    log = AuditLog(args.audit)
    gate = Oversight(log)
    try:
        if args.command == "pending":
            print("\n".join(gate.pending()) or "no pending cases")
        elif args.command == "verify":
            problems = log.verify(args.head)
            print("\n".join(problems) if problems else f"chain intact, {len(log.records())} records, head {log.head()}")
            return 1 if problems else 0
        elif args.command == "review":
            record = gate.review(args.case_id, args.reviewer, args.decision, args.note, args.final_tier)
            print(f"recorded {record['decision']} by {record['reviewer']} as record {record['seq']}")
        elif args.command == "release":
            print(gate.release(args.case_id, json.loads(Path(args.trace).read_text())["answer"]))
    except OversightError as refusal:
        print(f"REFUSED: {refusal}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
