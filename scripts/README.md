# Scripts

Run a script from the repository root with `uv run python scripts/<name>.py`. Some scripts work from
this repository. Others are kept only as the record of how the packs, fixtures and figures were
built: they need source documents, recordings or modules that are not published.

## Runs offline from this repository

| Script | What it does |
|---|---|
| `build_scenario_briefs.py --check` | Rebuilds the briefs from recorded calls in a temporary folder and compares them with the committed ones. Without `--check` it also records calls, which needs a module that is not published. |
| `build_problem_map.py` | Draws the map of rail releases. `--check` compares and writes nothing. |
| `benchmark_state.py`, `benchmark_table.py` | Write the benchmark states and table. `--check` compares and writes nothing. They ignore `--help`. |
| `notice.py` | Writes `NOTICE` from the source list. `--check` compares and writes nothing. It ignores `--help`. |
| `hb36_agent_intervals.py` | Compares two agent evaluation runs, with intervals, from their committed scores. |
| `agent_eval.py compare` | Compares two runs' scores over their shared prompts. |
| `migrate_exchanges_to_store.py` | Copies recorded upstream answers into the evidence store. |

## Calls live services

These need a network connection. They were not rerun for this page; each was only started.

| Script | What it does |
|---|---|
| `census_key_check.py` | Makes one request to see whether your Census key works. |
| `probe_apis.py`, `probe_hb49.py`, `probe_hb50.py` | Make single requests to the federal services and record the answers. The last two take a service and a path, and have no `--help`. |
| `fetch_allowlisted.py`, `fetch_cms.py`, `fetch_lodes.py` | Download source documents and the hospital, nursing home and workplace files. |
| `record_nws_fixtures.py`, `record_population_fixtures.py`, `record_facilities_fixtures.py`, `record_derivations.py` | Record the upstream answers that the tests and briefs replay. |

## Kept as a record: does not run here

| Script | What it made | What is missing |
|---|---|---|
| `build_packs.py` | The data packs | A parser module and the source documents |
| `cfr_currency_check.py` | The check of 49 CFR 172 against the current text | A parser module |
| `erg_keya.py`, `erg_keyb.py`, `erg_keyc.py`, `erg_join.py`, `erg_adjudicate.py` | The three independent readings of the ERG tables, and their comparison | The ERG files, the readings and, for `erg_keyb.py`, a model client |
| `erg_placards.py` | The ERG placard table | The ERG file |
| `mine_flag_rules.py` | The candidate flag rules | The ERG text and a model client |
| `build_symbols.py` | The map symbols | The symbol fonts |
| `build_incident_map.py` | The rail incident map | The rail accident file. `corpus/sources.yaml` gives its address. |
| `record_tool_call_seed.py`, `record_location_scenarios.py`, `promote_live_exchanges.py` | Recorded calls for the briefs and fixtures | The scenario manifest module. `build_scenario_briefs.py` imports the first, only for recording. |
| `render_evidence_fixtures.py` | The evidence appendix fixtures | Five recorded call bodies |
| `agent_eval.py run`, `score`, `report`, `audit` | The agent evaluation in `eval/agent_runs/` | The launch tool and the transcripts |

`corpus_text.py`, `incident_hotspots.py` and `runtime_paths.py` are modules that other scripts and
the tests import. They are not commands.
