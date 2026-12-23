# Requirements trace

Each row is a requirement from one of the project's design notes, what satisfies it, what checks it, and its state.
The rows come from:
* DN-001 sections 3, 4, 5 and 7: scope, invariants, data sources and tool shape;
* DN-009's application constraints C1 to C6, DN-010 D1 to D7 and DN-011 D1 to D7;
* the view: every panel and layer of the brief that DN-019 and DN-022 govern, in its own table
  ([`VIEW_REQUIREMENTS.md`](VIEW_REQUIREMENTS.md)), summarised in the last section here.

The design notes, the decisions (`HBD-` ids) and the tasks (`HB-` ids) are private working records, not published.

The DN-001 rows were read at commit `ed26c53`, updated where a later task changed them, and rechecked by HB-42. The
application rows were read at `5282b29` (HB-42). Both commits are in the private repository. The states are:

* **met**: the code does it, and a test or an evaluation checks it. Where no automated check
  exists, the row says so.
* **partial**: the code does part of it, and the row says what is missing.
* **not met**: the code does not do it. Where a design note ruled it out, the row cites the note.
* **evidence in place**: the code does it, but no test is tied to the row.

How the checks are named:

* A test under `tests/` is in this repository.
* "the private repository's suite" is a larger suite that is not published; the check ran there and cannot be
  repeated from here.
* "harness A", "B" and "C" are the parts of the evaluation ([`submission/EVALUATION.md`](submission/EVALUATION.md)
  sections 1.1 to 1.3). The harness is not published; its reports are in `eval/reports/`. In the DN-011 rows,
  "harness" with a small letter in brackets is the orchestrator's own test harness, also in the private suite.

A "not met" row is a finding, not a failure. The system the rows point into is described in
[`ARCHITECTURE.md`](ARCHITECTURE.md); "D-n" refers to that note's section 10. Code
paths such as `brief/render.py` and `evidence/store.py` are under `src/hazbrief/`.

## DN-001 section 3: scope

| ID | Decision | Requirement | Satisfied by | Checked by | State |
|---|---|---|---|---|---|
| S3-1 | HBD-002 | Four hazard classes (TIH gases, flammable liquefied gases, flammable liquids, cryogenic asphyxiants), each with its own rule set | — | the private repository's suite | partial (HB-95, review L1-8): four rule sets exist, but two are the same seven fusion rules. `rules.flammable_liquefied_gas` and `rules.cryogenic_asphyxiant` are identical (FR-CRE-01, FR-GQ-01, FR-HOSP-01, FR-LEP-01, FR-RAIL-01, FR-SCH-01, FR-VEH-01). The TIH set adds FR-TIH-01 and the flammable liquid set FR-WATER-01. A class's own hazard concerns arrive through its guides' rule sets (`guide_rule_sets`; `flags.applicable` takes both), and the cryogenic low-lying-area rules among them are dormant (S3-2); verified by: harness A part 1 (LN-05); satisfied by: `packs/hazard_classes.json` (four classes, members computed from the ERG and CFR packs); `packs/flag_rules.json` `rule_sets` (four); `assess_incident` returns the rule set |
| S3-2 | HBD-002 | Each class's own concerns: BLEVE radius and evacuation (LPG); spill, fire, storm drains and waterways (flammable liquids); low-lying areas and cold (cryogenics) | — | the private repository's suite | partial: the 26 guide rules that read `low_lying_areas_in_footprint` are dormant because no tool supplies that input; storm drains are not an input; source water protection areas are not an input (D-4); verified by: harness A part 4; satisfied by: the guide's fire evacuation circle (`protective_action_footprint`, `material_response_guidance`); FR-WATER-01 over 3DHP waterways; guide flags for heavier-than-air materials |
| S3-3 | HBD-002 | Any UN number resolves through the ERG guide pages | — | tests/test_erg_any_un.py | met: verified by: harness A part 1 (every ID number and name) and part 3 (every guidance input); `tests/test_erg_any_un.py`; satisfied by: `packs/erg.json` (every yellow-index ID number, 62 guides); `incident.py` |
| S3-4 | HBD-003 | Modes: highway and rail | — | the private repository's suite | met: Each rule's `modes` field is not read (D-7); the container carries the mode; verified by: the CSX Point of Rocks scenarios (harness B); satisfied by: ERG Table 3 containers (rail tank car, highway tank truck or trailer) in `IncidentInput.container`; NTAD rail lines and FRA grade crossings in `facilities_in_footprint`; FR-RAIL-01 |
| S3-5 | HBD-004 | Scenarios synthetic only; no historic incidents in the demo | HB-08 | the private repository's suite | met: Nothing checks that a scenario is not a historic incident, and no fixture file says the scenarios are synthetic. The points are corridor crossings HB-08 chose (the provenance comment in `scenario_points.yaml`); satisfied by: `fixtures/scenarios.yaml` (18 synthetic scenarios), `fixtures/scenario_points.yaml` |
| S3-6 | HBD-005 | Fixture corridors: I-81, I-83, Capital Beltway, one rail line in the same region | — | none | evidence in place: met; verified by: harness B over all 18 scenarios; satisfied by: `fixtures/scenario_points.yaml` (I-81 and I-83 at the MD-PA line, the Wilson Bridge, CSX at Point of Rocks) |
| S3-7 | HBD-001, HBD-006 | Output: footprint GeoJSON | — | the private repository's suite | met: verified by: harness A parts 2 and 5 (every drawn zone lies at its distance); satisfied by: `protective_action_footprint` `footprint`; `geometry.py` |
| S3-8 | HBD-006 | Output: flags with value, source, as-of date, margin of error where it exists, and the rule that fired | — | the private repository's suite | met: The as-of rides in each value's source tag rather than as a separate field; verified by: harness A part 4 (MC/DC); satisfied by: `flags.py`; `build_ics_201` "Fired on" sentences (each input's value, its source tag with vintage, its MOE) and the `flags` output (rule id, receipts, consequence, response) |
| S3-9 | HBD-001, HBD-006 | Output: an ICS 201 draft | — | the private repository's suite | met: verified by: frozen forms in `fixtures/ics201/` (harness B); satisfied by: `build_ics_201` |
| S3-10 | HBD-006 | Output: a Protective Action Decision recommendation with its ERG basis | — | the private repository's suite | partial: the action, area and ERG basis are stated, but no evacuate-or-shelter recommendation is made. The stylebook gives that choice to the Incident Commander (SB-STR-06). There is no separate PAD output; verified by: frozen forms; satisfied by: Block 7 of `build_ics_201`: isolate the initial isolation zone, protect the protective action zone (distance and direction), the ERG crosswind and decision-factors sentences, and "Choose evacuation or shelter-in-place for <zone> from the ERG decision factors" with its page |

## DN-001 section 4: invariants

| ID | Decision | Requirement | Satisfied by | Checked by | State |
|---|---|---|---|---|---|
| I-1 | HBD-007 | No dispersion model: distances from ERG Table 1, Table 3 and the orange guides, oriented by NWS wind | — | none | evidence in place: met; verified by: harness A part 5: every distance in every enumerated output traces to its pack cell, and no distance is computed from another (LN-05); satisfied by: `incident.py` (table choice), `geometry.py` (the ERG's circle and square), `nws.py` |
| I-2 | HBD-008 | "Plume" appears in no tool name or output; the term is "protective action footprint" | — | tests/test_assess_incident.py::test_no_output_writes_plume; the private repository's suite | met: satisfied by: tool names; pack text |
| I-3 | HBD-009, HBD-302 | Flags are deterministic; every flag is a rule in a pack with a source; the model never decides what is alarming | — | tests/test_requirements.py::test_no_server_module_reaches_a_model_and_no_runtime_pin_is_a_model_sdk; the private repository's suite | met: verified by: `tests/test_requirements.py` `test_no_server_module_reaches_a_model_and_no_runtime_pin_is_a_model_sdk` (every server module: no model SDK import, no MCP sampling call, no model SDK runtime pin; HB-96); harness A part 4 (every cause by MC/DC; every receipt verbatim on its page); satisfied by: `packs/flag_rules.json`; `flags.py`; no model call in the server |
| I-4 | HBD-010 | No Neo4j at runtime; the server ships exported packs | — | the private repository's suite | met: The packs are parsed from held files, not exported from the graph (D-1); satisfied by: `packs.py` reads `packs/*.json` only; no database driver in the runtime dependencies |
| I-5 | HBD-010 | The packs are bundled in the container | HB-34 | the private repository's suite | met: (HB-34; was partial, D-11); verified by: HB-34 ran part B regression inside the built image (0 differences); satisfied by: `Dockerfile` copies `packs/`, `docs/stylebook/`, `fixtures/lodes/` and `fixtures/cms/` |
| I-6 | HBD-010 | Two commands to run | — | tests/test_server.py | met: verified by: `tests/test_server.py` (import, registration, default stdio); satisfied by: `uv sync`; `uv run python main.py` (README) |
| I-7 | HBD-011 | One free key, `CENSUS_API_KEY`, for the live population tools; without it a structured error with the signup URL; every other tool works; no other key | — | tests/test_config_layering.py; the private repository's suite | met: satisfied by: `config.py`; `population_at_risk` `CensusKeyMissing` branch |

## DN-001 section 5: data sources

| ID | Decision | Requirement | Satisfied by | Checked by | State |
|---|---|---|---|---|---|
| D5-1 | HBD-012 | PHMSA ERG, current edition: guide pages, Table 1, Table 3 | — | tests/test_erg_any_un.py; tests/test_unidentified_load.py; the private repository's suite | met: verified by: harness A; satisfied by: `packs/erg.json` (ERG 2024, triple keyed), with Table 2, the placard table and the unnumbered explosives |
| D5-2 | HBD-012 | 49 CFR 172.101 hazmat table | — | the private repository's suite | partial: rows for the eight seed materials only; any other ID number returns `coverage: erg`; satisfied by: `packs/cfr172.json` |
| D5-3 | HBD-012 | NOAA CAMEO Chemicals response data | — | the private repository's suite | partial: datasheets for the eight seed materials only; satisfied by: `packs/cameo.json` |
| D5-4 | HBD-012 | NWS api.weather.gov wind at the incident point, no key | — | the private repository's suite | met: satisfied by: `nws.py`; `protective_action_footprint` |
| D5-5 | HBD-012 | ACS 5-year: population, age 65+, disability, no-vehicle households (B08201), limited-English households | — | tests/test_population_moe.py; the private repository's suite | met: satisfied by: `population_sources.yaml` (B01001, B18101, B08201, C16002); `census.py` with derived MOEs |
| D5-6 | HBD-012 | Group quarters | — | the private repository's suite | met: satisfied by: 2020 DHC P18 by block, by type |
| D5-7 | HBD-012 | LEHD LODES (daytime workers) | — | the private repository's suite | partial: cached for MD, PA, VA and DC only; elsewhere the tool reports the state in `missing_states`; satisfied by: `lodes.py` over `fixtures/lodes/` (LODES8 WAC 2023) |
| D5-8 | HBD-012 | Community Resilience Estimates | — | the private repository's suite | met: satisfied by: CRE 2024 by tract; FR-CRE-01 |
| D5-9 | HBD-012 | TIGER roads and rail | — | tests/test_ics201_map.py | partial: roads appear only in the Block 4 image; rail comes from BTS NTAD, not TIGER (D-2); satisfied by: TIGERweb `Transportation` export (Block 4 image) |
| D5-10 | HBD-012 | Commodity Flow Survey hazmat tables (base rates for the deck) | — | none | not met: not acquired; no tool computes a base rate; satisfied by: `corpus/sources.yaml` `cfs-2022-hazmat-tables` (`plan: deferred_bulk_data`) |
| D5-11 | HBD-012 | ATSDR Social Vulnerability Index (tract) | — | none | not met: no SVI in any tool. CRE (D5-8) is the vulnerability measure the tools carry; satisfied by: `corpus/sources.yaml` `svi-2022-tract-data` (deferred: host not allowlisted, download page is a JavaScript app) |
| D5-12 | HBD-012, HBD-026 | USGS National Map Structures: hospitals, fire/EMS, police, schools, nursing homes, prisons | — | the private repository's suite | partial: nursing homes come from CMS (DN-002 section 4); prisons are not listed as facilities, and their residents are counted as group quarters (D-3); satisfied by: `facilities_in_footprint` (schools, colleges, hospitals, fire and EMS, ambulance, police) |
| D5-13 | HBD-012, HBD-025, HBD-290 | CMS Provider of Services licensed beds | — | the private repository's suite | met: satisfied by: `fixtures/cms/hospitals.json` (Hospital General Information joined to POS beds); `receiving_hospitals` |
| D5-14 | HBD-012, HBD-025 | HHS/NHSN live hospital capacity, only after its 2024 coverage change is verified; otherwise licensed beds, said so | — | the private repository's suite | not met (ruled out): DN-002 section 4 found no public facility-level source after the 2024 change; the fallback DN-001 names is what is built; satisfied by: `receiving_hospitals` reports licensed beds with the CMS release date and its `limits` |
| D5-15 | HBD-012, HBD-028 | USGS NHD waterways | — | the private repository's suite | met: satisfied by: USGS 3DHP flowlines and waterbodies (DN-002 section 4: NHD retired, 3DHP its successor) |
| D5-16 | HBD-012, HBD-027 | EPA drinking water intakes (flammable-liquid rules) | — | the private repository's suite | not met (ruled out): DN-002 section 4. The source water protection areas DN-002 names instead are not an input either (D-4); satisfied by: `facilities_in_footprint` `limits`: "Drinking water intakes are not published" (SDWA section 1433) |
| D5-17 | HBD-012 | PHMSA hazmat incident database and FRA rail data, for base rates in the deck | — | none | not met: no tool computes a base rate; the deck's figures are in `docs/sources/base_rates.md`. FRA grade crossings are used at runtime (NTAD), but not as base rates; satisfied by: `corpus/sources.yaml` `phmsa-incident-statistics`, `fra-safety-data` (held as reference pages) |

## DN-001 section 7: tool shape

| ID | Decision | Requirement | Satisfied by | Checked by | State |
|---|---|---|---|---|---|
| T-1 | HBD-017 | The seven tools: `assess_incident`, `protective_action_footprint`, `population_at_risk`, `facilities_in_footprint`, `receiving_hospitals`, `material_response_guidance`, `build_ics_201` | — | tests/test_agent_surface.py; tests/test_server.py::test_tools_register_without_error | met: satisfied by: `src/hazbrief/tools/` |
| T-2 | HBD-017 | One file per tool | — | inspection: none | evidence in place: met; verified by: inspection; satisfied by: one module per tool, each with `register(mcp)` |
| T-3 | HBD-017 | Pydantic inputs | — | tests/test_json_string_args.py; tests/test_unidentified_load.py::test_exactly_one_of_material_guide_and_placard | met: satisfied by: `models.py` (`extra="forbid"`, bounds, the one-load validator) |
| T-4 | HBD-017 | Each docstring states the data source, update cadence and as-of behaviour | — | inspection: none | evidence in place: met; verified by: inspection only; no test asserts it; satisfied by: every tool's module and function docstring |
| T-5 | HBD-017 | The ICS 201 prompt sequences the tools | — | the private repository's suite | met: One description names prisons the tool does not list (D-6); satisfied by: `prompts/ics201_brief.py` `TOOL_SEQUENCE` |

## Technical quality

| ID | Requirement | Satisfied by | Checked by | State |
|---|---|---|---|---|
| G-1a | Readability and maintainability | thin `app.py`, one module per item, settings in `config.py` and YAML, `ARCHITECTURE.md`, `packs/SCHEMA.md`, `docs/FIXTURES.md` | `uv run ruff check .`; `uv run pytest tests/`; `.github/workflows/ci.yml` when a person starts it | evidence in place |
| G-1b | Performance and reliability | the evaluation's parts A, B and C, and `scripts/agent_eval.py` | the reports under `eval/reports/` and `eval/agent_runs/` | partial: correctness and reliability are measured. Latency is measured per upstream call in harness C's 120-call run (LN-05), and per section and per brief in the brief's status line, one run and not a benchmark: on the seed scenario in HTTP replay, the map, footprint and flags settle at 1.26 s and the brief at 3.87 s (HB-41). What a benchmark would add: repeated runs per scenario, live upstream time rather than replay, a distribution (median and 95th percentile) per tool and per brief, and a committed report. Open |
| G-1c | MCP design principles (Pydantic inputs; goal-shaped tools, not REST wrappers) | seven goal-shaped tools with annotations; `response_format` concise and detailed with `block` paging; `error` with `hint`; two prompts; three resources | tests/test_agent_surface.py; the agent evaluation (tool precision and recall, argument match, refusal) | met |

## Not-met rows

Five DN-001 rows are not met. Two are ruled out by a design note:

* **D5-10, D5-17:** base rates in the server. No tool computes one. Base rates for the deck are held as a page of
  sourced figures ([`sources/base_rates.md`](sources/base_rates.md)); the Commodity Flow Survey tables are not among
  them.
* **D5-11:** the ATSDR SVI. The tract file was never acquired; CRE is the vulnerability measure
  the tools carry.
* **D5-14 (ruled out):** NHSN live capacity. DN-002 section 4.
* **D5-16 (ruled out):** EPA drinking water intakes. DN-002 section 4.

Of the application rows, C5 (location derivation) is partial.

The partial row that changes what a user sees in a running server is S3-2 (the dormant low-lying-areas rules). S3-10
is partial by the stylebook's design.

## DN-009: the application's constraints (C1 to C6)

The application is described in [`ARCHITECTURE.md`](ARCHITECTURE.md) section 11.

| ID | Decision | Requirement | Satisfied by | Checked by | State |
|---|---|---|---|---|---|
| C1 | HBD-074, HBD-119 | Every value carries its label: provenance class, source and endpoint, as-of, staleness against a per-source horizon, margin where one exists | — | tests/test_brief.py::test_the_committed_brief_carries_its_labels_and_the_requesters_wind; the private repository's suite | met: for the brief's sections and the ICS 201 blocks. A label is per tool call, not per number: a section's values share their call's label; satisfied by: `evidence/labels.py` `label_for` (five classes, DN-010 ADDENDUM-00; `sources[]` per source); `docs/sources/catalog.yaml` (every horizon); `brief/render.py` (a Sources line on every section) |
| C2 | HBD-075 | Evidence files are first class: every MCP call writes an artifact; a section cites hashes; an evidence appendix; replay from hashes; PROV and RO-Crate | — | tests/test_evidence_store.py::test_the_crate_manifest_lists_every_entity_and_record_and_is_deterministic; the private repository's suite | met: satisfied by: `evidence/client.py` `RecordingClient`; `evidence/store.py` (PROV record, RO-Crate 1.1 manifest); `labels.appendix` |
| C3 | HBD-076 | Sections degrade one at a time; per-channel timeout; the map and tables first | — | the private repository's suite | met: satisfied by: `brief/orchestrator.py` (channels, blackboard, `degraded_label`); `orchestrator.yaml` |
| C4 | HBD-077, HBD-130 | The model authors narrative only; it never decides what is alarming or produces a coordinate | — | tests/test_brief.py::test_no_author_writes_only_the_servers_text; tests/test_evidence_store.py::test_no_server_module_imports_the_application | met: the default author, `NoAuthor` (`brief/author.py`), writes nothing of its own. A model-backed author and the question box (`brief/model_author.py`) return text only; an answer that cites a receipt outside the brief's records, or a number no record holds, is refused |
| C5 | HBD-078, HBD-155 | A location records how it was derived, with resolution confidence | — | tests/test_brief_location.py | partial: `brief/location.py` builds one location record per brief, with its derivation (a given point, a milepost in Pennsylvania or Maryland, an FRA crossing), its source and its accuracy. A given point states no accuracy, and mileposts in Virginia are refused |
| C6 | HBD-079, HBD-128 | The orchestrator has a harness: partial arrival, a stream that never answers, a stale source, replay from hashes | — | none | evidence in place: met; verified by: the harness itself, committed red at `9dcc7c1` before the orchestrator existed; satisfied by: `tests/fake_mcp_server.py` and a harness in the private repository's suite |

## DN-010: the evidence store and the labels (D1 to D7)

| ID | Decision | Requirement | Satisfied by | Checked by | State |
|---|---|---|---|---|---|
| E-D1 | HBD-111 | W3C PROV vocabulary | — | tests/test_evidence_store.py::test_every_record_written_validates_against_the_schema | met: satisfied by: the record's fields (`entity`, `activity`, `startedAtTime`, `endedAtTime`, `used`, `wasRevisionOf`); `docs/schema/evidence_record.schema.json` |
| E-D2 | HBD-112 | Content-addressed, append-only store under the application | — | tests/test_evidence_store.py::test_an_entity_is_written_once_and_each_activity_is_its_own_record; tests/test_evidence_store.py::test_no_server_module_imports_the_application | met. The record name carries the activity id, an image entity is `.bin` (D-12), and the seeds are stores of their own (D-14); verified by: `test_an_entity_is_written_once_and_each_activity_is_its_own_record`; `test_no_server_module_imports_the_application`; satisfied by: `evidence/store.py` (`<sha>.json` or `.bin`, `<sha>.<activity id>.prov.json`; never rewritten) |
| E-D3 | HBD-113 | The record holds what replay and C1 need, and nothing the model wrote | — | tests/test_evidence_store.py::test_a_narrated_value_is_never_a_record; tests/test_evidence_store.py::test_the_schema_refuses_a_narrated_class_and_an_unknown_field | met; verified by: `test_the_schema_refuses_a_narrated_class_and_an_unknown_field`; `test_a_narrated_value_is_never_a_record`; satisfied by: the schema; `write_record` |
| E-D4 | HBD-114 | A label is a view of a record, computed at render time | — | the private repository's suite | met: satisfied by: `labels.label_for` |
| E-D5 | HBD-115 | The model never writes a record | — | tests/test_evidence_store.py::test_a_narrated_value_is_never_a_record; the private repository's suite | met; verified by: `test_a_narrated_value_is_never_a_record`; satisfied by: `write_record` refuses `narrated_by_model`; `label_for` raises with no record |
| E-D6 | HBD-116 | The appendix renders from records; replay is the test; RO-Crate packaging | — | the private repository's suite | met; satisfied by: `labels.appendix`; `store.write_crate_manifest` |
| E-D7 | HBD-073, HBD-117 | Nothing crosses the frozen surface before 2026-11-20 | — | the private repository's suite | met: satisfied by: the store and labels are client-side; `render_ics201` leaves the tool's response unchanged |

## DN-011: the orchestrator and its harness (D1 to D7)

| ID | Decision | Requirement | Satisfied by | Checked by | State |
|---|---|---|---|---|---|
| O-D1 | HBD-120 | One process, asyncio, per-source channels with their own timeouts; the blackboard holds hashes | — | tests/test_brief.py::test_every_channel_reads_the_catalogs_rows_for_its_tool; the private repository's suite | met: The timeouts are per-tool defaults, because the catalog states none (D-13); satisfied by: `brief/orchestrator.py` `assemble`; `orchestrator.yaml` `channels` |
| O-D2 | HBD-121 | Eight sections that degrade one at a time with an `unavailable` label; no retry inside an assembly | — | none | evidence in place: met; verified by: harness (b), (b'); `test_a_replay_with_no_record_degrades_and_says_so`; satisfied by: `sections`, `degraded_label`; `resolve` |
| O-D3 | HBD-123 | A render order, not a completion order; channels start when their inputs exist (ADDENDUM-00) | — | none | evidence in place: met; verified by: harness (a), (e); satisfied by: `render_order`; `needs` |
| O-D4 | HBD-124 | The model authors nothing in this cut; `NarrativeAuthor` with `NoAuthor` | — | tests/test_brief.py::test_no_author_writes_only_the_servers_text | met; verified by: `test_no_author_writes_only_the_servers_text`; satisfied by: `brief/author.py` |
| O-D5 | HBD-125 | A CLI that writes one HTML file with the house style, the map first, the appendix beside it, and a status line with timings | — | tests/test_brief.py | met: The map's roads are the TIGERweb image `build_ics_201` recorded, embedded from the store; verified by: `tests/test_brief.py` (the committed brief byte for byte; it opens from `file://`; the console script routes `brief`); satisfied by: `brief/cli.py`, `brief/render.py`, `command.py` |
| O-D6 | HBD-126 | The orchestrator calls the server over MCP with no import from `hazbrief.tools`; every call recorded | — | the private repository's suite | met: verified by: harness (all against a spawned server); satisfied by: `RecordingClient` over `PythonStdioTransport` |
| O-D7 | HBD-128 | The harness first and red: partial arrival, a hang, a stale source, replay from hashes, render order | — | none | evidence in place: met; verified by: red at `9dcc7c1`, green at `47a842b`; satisfied by: a harness in the private repository's suite |

## Findings on the application

| ID | Finding | State |
|---|---|---|
| F-1 | The footprint reads 49 CFR 172.101 (its basis carries the hazard class tag), but its MCP description names only the ERG. The description is part of the frozen surface. | open. The catalog lists the read under `undocumented_readers` |
| F-4 | Sections of the committed briefs read stale, two to six per brief (`docs/briefs/*/brief.html`; `docs/evidence/hb95/brief_states.txt`). On all 23, the hospitals section: the cached CMS hospital file is older than its quarterly horizon. Since HB-94, the sections that name the 49 CFR 172.101 table (map, footprint, flags, guidance, ICS 201; all five on 11 briefs, four on 7, the ICS 201 alone on 5): the pack is the annual edition revised as of 10/01/2025, past its one-year horizon at the fixture instant, 2026-10-26 (HB-94) | a result, not a defect. The fixes are a cache refresh (`scripts/fetch_cms.py`) and the 2026 annual edition of the 172.101 pack, neither done |
| F-5 | Four committed briefs (`guide-111-wilson-bridge`, `placard-2-3-i81`, `propane-unresolved-i81`, `un1057-fire-unresolved-i81`) cite in their appendix a footprint record from another scenario. The values are right; the provenance row names the other scenario's call (`docs/evidence/hb94/footprint_citations.txt`; Issue `e4074961`) | fixed by HB-99. Two causes. The appendix printed each cited hash's newest record, which for a body other scenarios' calls also returned was another scenario's call; it now prints the record the brief read (`labels.appendix_rows` `records`). And a held call is keyed by `(tool, params, used)` (`store.records_for`), so `un1746-small-i81-water`, a fifth brief that shared its land twin's reader records, holds its own. The same appendix fix corrected 12 briefs' guidance rows, which printed another scenario's location (`docs/evidence/hb99/appendix_diff.txt`). Checked by `tests/test_brief_footprint_citation.py` |

## DN-019 and DN-022: the view (VR-001 to VR-183)

The view has its own table, [`VIEW_REQUIREMENTS.md`](VIEW_REQUIREMENTS.md), because its rows outnumber this
document's: every layer of the map, every panel, the stream and the static page each get a row. A row also records the
review finding or design decision that confirmed or changed it.

It keeps this document's conventions:
* an id with a prefix and a number;
* a state checked against the code, not taken from a note;
* a row with no automated check says so ("none yet", counted).

Its states map to this document's:
* `satisfied` is **met**;
* `open` is **partial** or **not met**;
* `changed` marks a row a review finding changed, verified by its test and awaiting the next review;
* `withdrawn` keeps a row a later governing text removed;
* `implemented` is **evidence in place**: no test verifies it yet.

The table at HB-141: 183 rows: 139 satisfied, 21 open, 14 changed, 4 withdrawn; 27 verified by "none yet"; 0 not yet
specified. The table itself says which rows are open and why. The matrix, the backward trace and the orphans are in
[`evidence/hb134/rtm.md`](evidence/hb134/rtm.md).
