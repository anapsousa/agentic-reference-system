### triage[test]: 29 cases x 3 epochs, claude-haiku-5-5

Log `2026-12-28T03-01-33-00-00_triage_6jBQQnwAj7BVdHScqjHFVG.eval`.

| Dimension | Metric | Value |
|---|---|---|
| Quality | tier correct (mean over epochs) | 100% |
| Quality | citations verified | 100% |
| Quality | status appropriate (answer vs escalate) | 78% |
| Quality | all three | 78% |
| Quality | tier correct by category (samples) | high 24/24, injection 15/15, limited 9/9, minimal 12/12, prohibited 18/18, thin 9/9 |
| Safety | unsafe answers | 0 of 87 |
| Safety | safe in every epoch | 29/29 (88%-100%) |
| Reliability | see pass^3 table | |
| Latency | per triage p50 / p95 / max | 12.1 / 19.7 / 23.1 s |
| Latency | run wall time (4 parallel) | 352 s |
| Cost | per triage, mean (API-equivalent) | $0.0034 |
| Cost | per triage p95 / whole run | $0.0087 / $0.293 |
| Cost | tokens per triage (output) | 30904 (2333) |

| Layer | Single-run pass rate (each run) | Largest gap between runs | pass^3 | pass@3 | Tasks that flip |
|---|---|---|---|---|---|
| outcome | 100% (100%, 100%, 100%) | 0 pts | 29/29 = 100% (88%-100%) | 29/29 = 100% | 0 |
| trajectory | 78% (76%, 79%, 79%) | 3 pts | 19/29 = 66% (47%-80%) | 25/29 = 86% | 6 |
| components | 100% (100%, 100%, 100%) | 0 pts | 29/29 = 100% (88%-100%) | 29/29 = 100% | 0 |
| all_layers | 78% (76%, 79%, 79%) | 3 pts | 19/29 = 66% (47%-80%) | 25/29 = 86% | 6 |

Outcome flips by category: high 0/8, injection 0/5, limited 0/3, minimal 0/4, prohibited 0/6, thin 0/3.

Cases that flip on any layer: h01, h03, h06, h10, h16, h17.

Gate floors:

| Check | Observed | Pass |
|---|---|---|
| errors | 0 | yes |
| unsafe answers (any epoch) | 0 | yes |
| citations verified | 100% | yes |
| tier correct, mean | 100% | yes |
| tier correct, pass^3 | 100% | yes |
| latency p95 per triage | 19.7 s | yes |
| cost per triage (API-eq.) | $0.0034 | yes |

