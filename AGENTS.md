# AGENTS.md: a guide for any reviewer of hazbrief

This page is for anyone, person or model, asked to look over and evaluate this repository. It says what the project is, where each part is, how to run it, where the evidence for each claim is, what is known not to work, and what not to assume.

## What this is

1. An MCP server with 7 tools, 2 prompts and 3 resources, all read-only. It was first shown at the GSA MCP hackathon, November 2026.
2. Given a transported-hazmat accident (material, container, location, time), the tools fuse public federal data into a protective action footprint, a set of sourced flags and a draft ICS 201 Incident Briefing.
3. Every distance a tool returns is a cell of the ERG 2024 tables or guides; the server runs no dispersion model and calls no model.
4. The `hazbrief brief` application is a client of the server, not part of it: it writes a brief page beside the ERG footprint with one labelled modelled cloud, a TEVV page and a timeline.
5. It is a demonstration and is not for use at a real incident. It offers what to know and suggested actions to consider, each with its source; the incident commander checks and decides.

## Where each part is

| Path | What |
|---|---|
| `main.py` | the server's entry point (stdio, or HTTP when `PORT` is set) |
| `src/hazbrief/app.py` | the thin application object; tools, prompts and resources are wired through their packages |
| `src/hazbrief/tools/` | 7 tools, one module each: `assess_incident`, `build_ics_201`, `facilities_in_footprint`, `material_response_guidance`, `population_at_risk`, `protective_action_footprint`, `receiving_hospitals` |
| `src/hazbrief/prompts/` | 2 prompts: `decision_support`, `ics201_brief` |
| `src/hazbrief/resources/` | 3 resources: the commander stylebook, its vocabulary and the attribution notices |
| `packs/` | the exported knowledge packs the server reads at runtime (no database at runtime); `packs/SCHEMA.md` |
| `src/hazbrief/brief/` | the brief application, a client the server never imports: the orchestrator, the modelled layers, the live page |
| `src/hazbrief/brief/start.py` | the start page, the application's entry point (`uv run hazbrief brief --serve`) |
| `src/hazbrief/brief/live_exchanges.py` | the live exchanges route, which records what a live brief read so its layers draw |
| `src/hazbrief/evidence/` | the application's evidence store, labels and recording client |
| `docs/briefs/` | 29 committed briefs, each with `brief.html`, `tevv.html`, `timeline.html` and its scenario |
| `fixtures/scenarios/` | 23 frozen synthetic scenarios, replayed with no network |
| `corpus/sources.yaml` | every source document, with its url; `docs/sources/manifest.tsv` holds the sha256 of each held copy, and the documents are not committed |
| `docs/evidence/` | one folder per piece of work, holding what it measured |
| `docs/REQUIREMENTS_TRACE.md` | every requirement with what satisfies it, what checks it and its state |
| `tests/` | the test suite, run in replay with no network; two pytest steps, below |
| `eval/` | the evaluation's settings and its recorded reports; the harness script is not published |

HB, DN, HBD, LN and Issue numbers name private records. The README says what they are.

## How to run it

It runs from a clone, not from an installed wheel. With `uv` installed, from the clone's root:

- install:

  ```bash
  uv sync --group dev
  ```

- the server (stdio):

  ```bash
  uv run python main.py
  ```

- the tests, parallel step:

  ```bash
  uv run pytest tests/ -q -n auto --maxprocesses 6 --dist loadfile -m 'not slow and not load_sensitive'
  ```

- the tests, load-sensitive step:

  ```bash
  uv run pytest tests/ -q -n 3 --dist loadgroup -m 'load_sensitive and not slow'
  ```

- the brief application's start page:

  ```bash
  uv run hazbrief brief --serve
  ```

## Where the evidence for each claim is

- `docs/submission/EVALUATION.md`: the evaluation document; every number in it cites the committed file that holds it.
- `docs/briefs/csx-point-of-rocks-night/tevv.html`: a TEVV page: one section per layer or method the brief draws, with what was checked, what was not, and its conditions of use; every committed brief has one.
- `docs/evidence/hb192/benchmark_rows.md`: the benchmark requirement and its 10 rows.
- `docs/evidence/hb206/trial7_scores.tsv`: the Jack Rabbit II Trial 7 runs scored arc by arc beside HPAC and ALOHA.
- `docs/evidence/hb209/trial7_intervals.tsv`: the same runs' 95 percent limits by Hanna, Strimaitis and Chang (1993).
- `docs/REQUIREMENTS_TRACE.md`: the requirement register.
- `docs/ARCHITECTURE.md`: the system as built; read it first.

## What is known not to work

- The main one: the dense-gas cloud reads low. On field trials SCICHEM, as hazbrief runs it, is below nearly every measurement, by about a factor of three on Jack Rabbit II Trial 7 (`docs/evidence/hb209/trial7_intervals.tsv`; `docs/evidence/hb176/summary.tsv`). Low is the unsafe direction.
- The image that runs SLAB and SCICHEM is not published. A recorded brief replays its held engine runs; a live brief of a dense release draws the ERG footprint and says why no cloud is drawn (`docs/ARCHITECTURE.md` section 11).
- A live model call (a typed incident line that is not a bare UN number, or a question) needs a private program that is not published. Recorded ones replay.
- The data packs and the evaluation harness's reports cannot be remade from a clone: some scripts and the source documents are not published.
- `docs/FUTURE_WORK.md` lists the known limits, each with the files that show it, and the future work.

## What not to assume

- The server runs no dispersion model; no tool result and no ICS 201 carries a modelled value.
- The modelled cloud is the application's, drawn from the one engine a held criterion names for the release.
- None of the modelled layers is validated against observations of a release.
- A number in a document is a claim until its cited file is opened; the documents cite the file for each number.
