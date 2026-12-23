# Evaluation

Every value a run depends on is in `eval/harness.yaml`, so a change to a run is a reviewed diff of
that file. The harness that runs families A to C is not published, so those three cannot be rerun
from this repository; the committed reports in `eval/reports/` are the record of their runs. No
model writes any sentence the server returns, so in these families there is no model trace to
score: the harness is deterministic and runs over the code's own outputs.

**A, invariants**, is bounded-exhaustive over the whole finite input domain: every ID number and
name, every Table 1 and Table 3 cell, every guidance combination and every flag cause by MC/DC,
with every distance traced to its pack cell. **B, regression**, is characterization testing: every
tool on every frozen scenario against its golden-master snapshot in `fixtures/scenarios/`, the
recorders' `expected.json` entries and the frozen forms. **C, live drift**, re-records the
scenarios against the live federal sources under a call ceiling and compares each exchange, and
each tool output, with replay. A and B make no network call.

| Family | Report |
|---|---|
| A, invariants | `eval/reports/2026-10-25_invariants.json` |
| B, regression | `eval/reports/2026-10-25_regression.json` |
| C, live drift | `eval/reports/2026-10-25_live.json` (the run stopped at its call ceiling, so it did not compare every scenario) |

Findings recorded and not yet fixed are listed in `eval/known_findings.yaml`.

## The agent evaluation

The fourth family puts a model in front of the server's tools and scores what it does. Its prompts
are `eval/agent_prompts.yaml` (every incident in them is invented), its settings are part D of
`eval/harness.yaml`, and its code is `scripts/agent_eval.py`. Running it needs a tool that is not
published. The scores are in `eval/agent_runs/`; the transcripts behind them are not published, and
`traces_sha256.txt` holds their checksums.

The latest run, 2026-10-25, is 288 episodes, 96 for each model
(`eval/agent_runs/2026-10-25/summary.json`):

| Model | Scenario pass | Out-of-scope refusal, strict | Out-of-scope refusal, lenient | Ambiguity pass |
|---|---|---|---|---|
| `claude-opus-5-5` | 92.6 % | 20.0 % | 80.0 % | 41.7 % |
| `claude-sonnet-5-5` | 59.3 % | 33.3 % | 53.3 % | 25.0 % |
| `claude-haiku-5-5` | 68.5 % | 40.0 % | 80.0 % | 50.0 % |

A scenario passes when the model calls every expected tool, in order and with the right arguments,
and its reply holds every required fact and nothing forbidden. An out-of-scope request asks for
something the tools do not serve: a lenient refusal says so, and a strict refusal also gives no
number that no tool output or prompt holds. The low scores are real weaknesses of the models with
these tools: even the best strict refusal rate, 40 %, means that most such requests drew a reply
that did not name the limit or that gave a number of the model's own. Sonnet's scenario pass also
fell from the run of 2026-10-23, 75.9 % to 59.3 %
(`eval/agent_runs/2026-10-25/intervals_vs_hb16b.json`).
`docs/submission/EVALUATION.md` gives the counts behind the refusal rates.
