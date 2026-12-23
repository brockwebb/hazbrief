<p align="center"><img src="docs/assets/hazbrief-mark.svg" width="180" alt="hazbrief logo"></p>

# hazbrief

**This is a demonstration.** The incidents in it are invented, it is not for operational use at a real
incident, and it is not a government product. It is a personal project; no agency has reviewed or endorsed it.

Tell hazbrief about a leaking truck or rail car (material, container, place, time) and it draws on public federal
data to give back a protective action area, sourced flags, and a draft ICS 201 Incident Briefing. It is an MCP server
with seven tools, and an application, `hazbrief brief`, that calls those tools and draws one page with a map. It was
first built for the GSA Model Context Protocol Server and SI Agent Government Hackathon in 2026.

**Who already plans for a release.** Every facility under EPA's Risk Management Program must
analyse and report a worst-case release scenario (40 CFR 68.25; about 11,740 facilities have filed
current plans), and every local emergency planning committee must plan for releases, transport
routes included (EPCRA section 303). hazbrief gives the same fused picture for a what-if release. A worst-case
scenario builder is not built (`docs/evidence/hb216/planning_uses.md`).

**The distances and the cloud are different things.** Every distance a tool returns is a cell of the Emergency
Response Guidebook (ERG 2024), and that is the protective action distance; the server runs no dispersion model. The
application also draws one labelled gas cloud beside it, from a published model chosen by the chemistry of the
release. That cloud model reads low against field measurements: by about three times in the one chlorine trial
compared (Jack Rabbit II, Trial 7), and below every arc of the night-time trials. It is not validated against a real
release, so read the cloud as a picture of where the gas may go and when, not as a safe edge. The full comparison is
in [`docs/submission/EVALUATION.md`](docs/submission/EVALUATION.md) and on the test page of every brief.

## What runs from here and what is only a record

- **Runs:** the seven tools, live or in an MCP client; the `hazbrief brief` application, live or replaying the 28
  recorded briefs; the HTTP container; the test suite; and the scripts `scripts/README.md` lists as runnable.
- **Needs something that is not published:** a live gas cloud needs the image that runs the SLAB and SCICHEM engines
  (without it a live brief draws the ERG distances and says why there is no cloud); reading a typed sentence with a
  model, and the question box, need a private program (a UN number on its own and the form's own fields work without
  it).
- **Record only:** the evaluation harness, the pack builder and the source documents are not here. Their results are:
  `eval/reports/`, `packs/`, `docs/evidence/` and the source list.

Documents and comments carry numbers such as HB-111 (a task), DN-020 (a design note), LN-05 (a lab note) and HBD-375
(a decision). They are labels from the project's private working record, kept so that related lines can be matched.
The records themselves are not published, and nothing here depends on reading one.

**Where things are**

| What | Where |
|---|---|
| The code | start at [Run](#run), then [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) |
| The pitch deck | [`docs/submission/pitch_deck.pdf`](docs/submission/pitch_deck.pdf), 15 slides, and [`docs/submission/pitch_deck.html`](docs/submission/pitch_deck.html), the same slides |
| The technical deck | [`docs/submission/deck.html`](docs/submission/deck.html): the evidence behind each pitch slide (needs a network connection for reveal.js) |
| The evaluation | [`docs/submission/EVALUATION.md`](docs/submission/EVALUATION.md); its results at a glance are at the top |

## Tools

| Tool | Returns | Data source | As-of |
|------|---------|-------------|-------|
| `assess_incident` | ID number, names, ERG guide, TIH, hazard class rule set, 49 CFR 172.101 class and labels, CAMEO datasheets, which ERG table applies, day or night with sunrise and sunset, source tags; for a load with no ID number or name, the guide its placard sends it to (or the guide number given) and how | ERG 2024 with its Table of Markings, Labels and Placards, 49 CFR 172.101, CAMEO (packs); sunrise and sunset calculated (NOAA solar equations) | `pack_versions`; no network call |
| `protective_action_footprint` | GeoJSON initial isolation zone (circle) and, for a Table 1 material, protective action zone (downwind square); fire isolation circle; distances in metres and as the ERG prints them; the table row; the wind used and its band. A load the ERG answers with several candidates (a name under two ID numbers, an ID number under two guides, a placard several rows match) is drawn once per candidate, the one with the largest distances marked governing, with the `ambiguous_material` flag | ERG 2024 (packs); wind from the caller or the NWS forecast grid (api.weather.gov) | the wind's `as_of` and the NWS response headers |
| `population_at_risk` | Inside a footprint (or any polygon): nighttime residents and group quarters by type and block; daytime jobs; people 65 and over, people with a disability, households with no vehicle, limited English speaking households, group quarters population, each with a derived margin of error; the CRE count of people with three or more vulnerability components; which count the period makes primary; the flag-rule inputs; `limits` | TIGERweb 2020 tabulation blocks, block groups, tracts; 2020 Census DHC P1, P18 (block); ACS 2020-2024 5-year (block group or tract); LEHD LODES8 WAC 2023 (cached state files, `scripts/fetch_lodes.py`); CRE 2024 (tract). Area-weighted allocation; derived MOEs by the ACS Handbook and OnTheMap EM rules. Requires `CENSUS_API_KEY` | each count's `as_of`; `basis` source tags |
| `facilities_in_footprint` | Inside a footprint: schools and colleges, hospitals, nursing homes, fire/EMS, ambulance and police stations (each with zone, source id, as-of); waterways with length or area inside and whether any touches the isolation zone; rail segments (owner, length inside) and at-grade crossings (crossing id); the flag-rule inputs; sourced `limits`; a failed source is reported and the others still answer | USGS National Structures Dataset; CMS Nursing Home Provider Information (cached); USGS 3DHP flowlines and waterbodies; BTS NTAD North American Rail Network Lines and FRA Railroad Grade Crossings | each facility's `as_of`; `basis` source tags |
| `receiving_hospitals` | Hospitals with emergency services outside the footprint, nearest first by straight-line distance from the footprint's upwind edge: beds, type, distance, bearing, and whether the straight line from that edge crosses the protective action zone; hospitals inside the footprint listed apart as casualty sites; `limits` (straight-line, not drive time; no trauma level or burn capability) | CMS Hospital General Information joined to CMS Provider of Services beds on the CCN, placed by the Census Geocoder and, where it fails, the USGS Structures hospital at the same address (cached, `scripts/fetch_cms.py`; 94.4 % placed) | `basis` source tags (CMS release dates) |
| `material_response_guidance` | The material's ERG orange guide by section (potential hazards, public safety, emergency response), every line as printed with its PDF page, marked as a quotation; selected by the incident (fire subsection first and the guide's fire evacuation when fire is involved; the Small or Large Spill lines by spill size; the "(P)" sentence only for a P guide; the Table 2 note for a water-reactive material spilled in water), every line left out named with its reason; the General First Aid section the guide refers to, with its page | ERG 2024 orange guides (packs) | `pack_versions`; no network call |
| `build_ics_201` | A draft FEMA ICS Form 201, block by block in the form's numbering: 1 Incident Name (material, place or county, state, date); 3 Date/Time Initiated with day or night; 4 Map/Sketch, an SVG sketch (footprint, wind arrow and speed, facilities, crossings, receiving hospitals, county line, scale bar, north arrow over TIGERweb roads) plus the same features as GeoJSON, and the ERG app link; 5 where the spill is, the material and its distances, at most ten fired flags (high first; each names the value it fired on, then its ERG consequence and response), population, facilities, and the limits that change how those numbers read; 6 the server and pack versions; 7 the ERG protective action sentences; 10 the nearest five receiving hospitals as a table. Annex A lists every limit and every source with its as-of. Blocks 2, 8 and 9 and the names and signature are left blank for the Incident Commander. Every sentence and table row carries receipts (a tool output path with its value, or an ERG page). By default (`response_format: concise`) the tool returns the Markdown form, every sentence with its source tag, and the GeoJSON, which fits an MCP client's cap on a tool result (Claude Code's is 25,000 tokens by default); `detailed` adds the blocks with their receipts, Annex A and the fired flags, and `block` returns them a part at a time; `include_map_svg` adds the SVG sketch, which puts the result over that cap. Block 3 prints local time beside UTC, in the zone NWS gives for the spill point; an unresolved load is named by its candidates in Block 1 and Block 5, and the sketch dashes the non-governing ones | the six tools above, run on the incident, and the flag rules over their outputs; TIGERweb places and counties (`tigerWMS_Current`) and roads (`Transportation` export); the held ICS 201 form's block list (`src/hazbrief/ics201.yaml`). No model writes any sentence | each sentence's source tag; Annex A |

Every ERG ID number resolves with its ERG rows (Tables 1 to 3 and its guide); CFR rows,
CAMEO and the hazard class rule set are packed for the eight seed materials (UN1005,
1017, 1075, 1202, 1203, 1951, 1977, 1978), and any other ID returns `coverage: erg`. A
load with no ID number or name is given by its `placard` instead of `material`:
the class or division printed on it (2.3), a word printed on it (OXYGEN), DANGEROUS, or
none when no placard can be seen. The ERG's Table of Markings, Labels and Placards
(keyed into the pack by two keys) sends it to a guide, or the caller gives
`guide_number` (111, Mixed Load/Unidentified Cargo; 112 and 114, explosives). The tools
then run that guide, draw its circles, and say that Table 1 needs the material. The
explosives the yellow index lists by name with no ID number ("Blasting agent,
n.o.s.", "Ammonium nitrate-fuel oil mixtures", which answers to ANFO by 49 CFR 173.59,
and the two division rows) are given as `material` and take the same guide branch
(`coverage: unnumbered`). A generic name answers without its ", n.o.s.". An input
the ERG cannot answer returns `error` with a `hint`, never a guess. No tool runs a dispersion
model.

## Run

Install [uv](https://docs.astral.sh/uv/) first (it fetches the right Python and the dependencies), then clone and
check that the suite and the linter pass. hazbrief runs from its clone, not from an installed package:

```bash
git clone https://github.com/brockwebb/hazbrief.git
cd hazbrief
uv sync --group dev
uv run pytest tests/ -q -n auto --maxprocesses 6 --dist loadfile
uv run ruff check .
```

### Connect an MCP client

The server speaks MCP over stdio. A client starts it with `uv run python main.py` in the
repository. Replace `/path/to/hazbrief` below with the absolute path of your clone.

Claude Code, one line:

```bash
claude mcp add hazbrief -- uv run --directory /path/to/hazbrief python main.py
```

Claude Desktop, in `claude_desktop_config.json` (or any client that takes an `mcpServers` block):

```json
{
  "mcpServers": {
    "hazbrief": {
      "command": "uv",
      "args": ["run", "--directory", "/path/to/hazbrief", "python", "main.py"]
    }
  }
}
```

MCP Inspector, to call the tools by hand from a browser:

```bash
npx @modelcontextprotocol/inspector uv run --directory /path/to/hazbrief python main.py
```

The client lists seven tools. One call: a large chlorine spill from a rail tank car near Point
of Rocks, Maryland, on an October afternoon. `assess_incident` needs no key and no network.

```json
{
  "incident": {
    "material": "UN1017",
    "container": "Rail tank car",
    "location": {"latitude": 39.2756, "longitude": -77.5394},
    "incident_time": "2026-10-21T14:00:00-04:00",
    "spill_size": "large",
    "fire_involved": false
  }
}
```

The first fields of its result, as the server returned them, abridged. `basis` gives each part
of the answer a source tag and a page locator.

```json
{
  "coverage": "full",
  "material": {"un_number": "1017", "id_number": "UN1017", "names": ["Chlorine"], "matched_name": null},
  "guide": {"number": "124", "title": "Gases - Toxic and/or Corrosive - Oxidizing"},
  "tih": true,
  "erg_table": {
    "table": "Table 3",
    "spill_size_used": "large",
    "container": "Rail tank car",
    "also_guide_fire_distances": false,
    "reason": "Large spill of UN1017: Table 1 refers to Table 3, the rail tank car row."
  },
  "day_night": {"period": "day", "sunrise": "2026-10-21T07:26:25-04:00", "sunset": "2026-10-21T18:22:26-04:00"},
  "hazard_class": {"class_id": "tih_gas", "title": "toxic inhalation hazard gases", "rule_set_id": "rules.tih_gas"},
  "basis": [
    {"supports": "ID number, names and guide", "tag": "[ERG 2024 yellow index, UN1017]", "locator": "erg2024-en-pdf#p31"}
  ]
}
```

`protective_action_footprint` and `build_ics_201` take the same `incident` object. Ask the
client for the footprint and the ICS 201 on the same spill. Give them a `wind` beside the
incident too, for example `{"speed_kmh": 13, "direction_deg_from": 270, "observed_at":
"2026-10-21T13:40:00-04:00", "source": "worked example wind"}`. Without one, the footprint reads
the NWS forecast grid, which covers only the coming week, so an October 2026 incident time gets
the refusal "it does not cover". The grids recorded for the frozen scenarios ended on
2026-10-28 ([`docs/FIXTURES.md`](docs/FIXTURES.md)). Supply `wind`, or run live with an incident
time inside the coming week.

### Over HTTP, in a container

The image every HTTP deployment uses (`Dockerfile`) serves `/mcp`, `/health` and `/version` on
port 8080. Create `.env` first: `docker run --env-file` refuses to start without the file.

```bash
cp .env.example .env            # then set CENSUS_API_KEY in .env for the population tools
docker build -t hazbrief .
docker run --rm -p 127.0.0.1:8080:8080 --env-file .env hazbrief   # http://localhost:8080/mcp
```

The HTTP route has no authentication, so it is local only: the server binds 127.0.0.1, the
container's port is published on 127.0.0.1, and `server.json` lists no remote
([`docs/SECURITY.md`](docs/SECURITY.md), "The HTTP route's exposure").

Without Docker, set `MCP_TRANSPORT=streamable-http` (or let the host inject `PORT`).

### The application: one brief from the seven tools

The `hazbrief brief` application calls the seven tools as an MCP client and writes one brief,
every value labelled, with an evidence appendix beside it
([`docs/OPERATIONS.md`](docs/OPERATIONS.md)). It runs from a clone, not from the container
image. To start it and reach its start page:

```bash
uv run hazbrief brief --serve
```

The start page, at http://127.0.0.1:8790/, has two parts. The first lists the prepared
scenarios that have a recorded brief: the place, the material by its ERG name and ID number,
the container, the time the run is for and whether it is day or night, each read from the
scenario's record. "Open the recorded run" serves that brief as committed, under a banner that
says it is a replay and gives the recording's date. "Run it with today's conditions" copies the
scenario's material, container, quantity and place into the entry form, with now as the start
time and today's forecast as the weather; every field can be changed, the place included,
before Build. The second part, "Enter a new incident", is the entry form. One server serves one
brief: stop it with Ctrl-C and start it again for another.

Each brief can also be written or served on its own:

```bash
uv run hazbrief brief docs/briefs/csx-point-of-rocks-day/scenario.json --out /tmp/brief            # live
uv run hazbrief brief docs/briefs/csx-point-of-rocks-day/scenario.json --out /tmp/brief \
  --replay --now 2026-10-26T12:00:00Z --no-google                                                  # from the stores
uv run hazbrief brief docs/briefs/csx-point-of-rocks-day/scenario.json --serve \
  --replay --now 2026-10-26T12:00:00Z --no-google                                                  # the live page
```

`--serve` writes no file. It serves the brief's live page at http://127.0.0.1:8790/ (loopback
only) and opens it, unless `--no-open` is given. The sections arrive as they settle, and the
finished page checks its hash against the static `brief.html`. Ctrl-C stops it.

The live page's display is one person's design from experience. Improving it needs design
sessions and testing with responders; the aim of this version is that a capable person put in
the chair can do a good enough job with it, and that what it shows is believable.

The `--replay` line uses the flags `docs/OPERATIONS.md` uses, so its `brief.html` equals the
committed `docs/briefs/csx-point-of-rocks-day/brief.html`: `--now` fixes the instant the labels'
staleness is judged at, and `--no-google` draws the map with the vendored Leaflet, never a Google
key.

Each brief writes `tevv.html` beside `brief.html`: its test, evaluation, verification and validation page, one
section per thing the brief draws or states from a method. A reference number such as T7 at the end of a layer's row
or popup opens that section; the same number means the same section on every brief.

Each brief also writes `timeline.html` and `timeline.csv`. The timeline is evidence and the exercise
events list, not the commander's decision view. Where the modelled cloud is drawn, the
Timeline page lists what it reaches and when, in time order: one row per place and health-effect level, with the
expected occupancy for that kind of place at that hour (from typical hours, sourced or marked assumed), what held
sources say to consider (quotations with their pages), and who can confirm it. The brief's first view shows the next
three rows; selecting one moves the time control to that moment. `timeline.csv` is the same record as an exercise
events list in HSEEP's MSEL columns, marked EXERCISE, with the planner's columns left empty. Where no cloud is drawn
the page says why in one line.

### The gas cloud engines

SLAB and SCICHEM run in a second image that is not published. A replayed brief (`--replay`, and every committed
brief) reads each engine run from `fixtures/evidence/slab_runs/` and `fixtures/evidence/scichem_runs/`, keyed by its
input, and never starts an engine, so the committed briefs rebuild byte for byte without it. A live brief without the
image draws the ERG distances and says that the cloud was not modelled. For SLAB alone, `HAZBRIEF_SLAB_BIN` can name
a local SLAB binary. [`NOTICE`](NOTICE) has both engines' licence terms.

### The key

The Census Data API has required a free key for data requests since May 2026; get one at
https://api.census.gov/data/key_signup.html and set it as `CENSUS_API_KEY`. Every tool but
the live population tools works without it, and a recorded run replays with no key.
Without it those tools return a structured error carrying the signup URL. No other key
is required. `uv run python scripts/census_key_check.py` makes one
real data request (one county, `scripts/census_key_check.yaml`) and says whether the key
works; a request without a key is redirected to the API's "Missing Key" page
(`docs/evidence/hb215/census_key.tsv`).

## Evaluation

The evaluation document, with its method, results and limits, is
[`docs/submission/EVALUATION.md`](docs/submission/EVALUATION.md). The harness that produced the results is not in this
repository; its committed reports are:

* **A, invariants** (`eval/reports/2026-10-25_invariants.json`): every ERG ID number and name, every Table 1 and
  Table 3 cell, every material and guide, every flag rule. 24,846 footprints reached all 3,374 pack cells and 62 of 62
  guides; 106,174 distances were traced to their cell; no failure.
* **B, regression** (`eval/reports/2026-10-25_regression.json`): 18 scenarios and 7 tools gave 121 outputs, compared
  with 26 `expected.json` entries and 12 frozen files; 0 differences.
* **C, live drift** (`eval/reports/2026-10-25_live.json`): no drift in any field the server reads, but only 8 of 17
  scenarios were compared before the run reached its limit of 120 calls. An earlier run, on 2026-10-21, compared 61
  exchanges: 59 were unchanged and 2 Census tables were reordered.

`eval/known_findings.yaml` lists one open agent finding: one model wrapped a request twice. The server now refuses
that shape with a hint; the cause is not established.

## Configuration

Settings come from two dotenv files, layered:

1. `~/.secrets/master.env`: an optional settings file shared by several projects, outside every repository
   (mode 600). Set `HAZBRIEF_MASTER_ENV` to use another path. A path set that way must
   exist, but the default may be absent.
2. `.env` at the repository root: this project's values and overrides (gitignored). It
   is found from the package, not the working directory, so a client that launches the
   server from elsewhere (Claude Desktop, MCP Inspector) still reads it.
   Copy `.env.example`, which names the key, with its signup URL, and the settings
   an operator usually sets. Every setting in `config.py` can be set by the variable of its
   name.

The project file wins over the master, and an exported environment variable wins
over both. A variable left blank (`CENSUS_API_KEY=`) is ignored, so a copied
`.env.example` does not hide a key in the shared file.

A container never receives the master file. `.dockerignore` excludes `.env`, and the
container gets only the variables `.env.example` names, by `docker run --env-file`
or the platform's secret store.

## Data sources and attribution

The notices each source's terms ask for (the same text the server
serves as its `attribution` resource, `docs/stylebook/ATTRIBUTION.md`). No agency
named here endorses, certifies or is affiliated with this server, and none of their
logos or seals is used.

- **U.S. Census Bureau.** This product uses the Census Bureau Data API but is not
  endorsed or certified by the Census Bureau. Daytime worker counts come from LEHD
  Origin-Destination Employment Statistics (LODES); requested citation form:
  U.S. Census Bureau, "{File Name}," LEHD Origin-Destination Employment Statistics,
  {Vintage}, https://lehd.ces.census.gov/data/lodes, accessed on {Date}. Boundaries
  come from the Census TIGERweb services. Source: U.S. Census Bureau.
- **U.S. Geological Survey.** Facility locations come from The National Map
  Structures service. Credit: U.S. Geological Survey. USGS-authored or produced data
  are in the U.S. public domain.
- **National Weather Service.** Wind at the incident point comes from the National
  Weather Service API (api.weather.gov). NWS web content is in the public domain
  unless specifically noted otherwise, and is provided as is. No endorsement by or
  affiliation with NOAA or the NWS is implied.
- **Centers for Medicare & Medicaid Services.** Licensed bed counts come from the CMS
  Provider of Services data (data.cms.gov). Works of the U.S. Government are in the
  public domain; no government endorsement is implied (42 U.S.C. 1320b-10).
- **Emergency Response Guidebook.** Initial isolation distances, protective action
  distances and guide text come from the Emergency Response Guidebook 2024 (ERG2024),
  U.S. Department of Transportation, Pipeline and Hazardous Materials Safety
  Administration. The server reproduces table values and guide text without
  modification.

Each knowledge pack in `packs/` also carries its own `attribution` block: a credit per
source document and the source's reuse notice verbatim (ERG 2024 p. 382 "Reproduction
and resale"; the CFR edition notice on NARA's seal; the CAMEO Chemicals site owner).
See [`packs/SCHEMA.md`](packs/SCHEMA.md).

## The knowledge base

The server's knowledge base is the exported packs in `packs/`: plain JSON files, read at
run time with no database. They were built
by `scripts/build_packs.py` from source documents. The source texts are not redistributed; what ships is each source's identity,
[`docs/sources/manifest.tsv`](docs/sources/manifest.tsv): one row per document, with the
URL it was taken from and the sha256 of the bytes held, so any document can be fetched
again and checked against it.

To open a pack, read it as JSON:

```bash
uv run python -c "import json; p = json.load(open('packs/erg.json')); print(sorted(p))"
```

Each pack's format is in [`packs/SCHEMA.md`](packs/SCHEMA.md) and its JSON Schema in
`packs/schema/` (for example `packs/schema/erg.schema.json`); its `attribution` block names
the source documents it was built from.

## Documents

* [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md): the system as built. Read it first.
* [`docs/OPERATIONS.md`](docs/OPERATIONS.md): run the server, run a brief live or from the records, read a brief.
* [`docs/SECURITY.md`](docs/SECURITY.md): the trust boundary, secrets, input checks, and what is not done.
* [`docs/submission/EVALUATION.md`](docs/submission/EVALUATION.md): method, results, limits and lessons.
* [`docs/REQUIREMENTS_TRACE.md`](docs/REQUIREMENTS_TRACE.md): each requirement, what satisfies it and what checks it.
* [`docs/FUTURE_WORK.md`](docs/FUTURE_WORK.md): the product's known limits and what is not built.
* [`packs/SCHEMA.md`](packs/SCHEMA.md) and [`docs/FIXTURES.md`](docs/FIXTURES.md): the pack and fixture formats.
* [`AGENTS.md`](AGENTS.md): a guide for any reviewer, a person or a model.
* [`NOTICE`](NOTICE): the licences and notices of everything here, generated by `scripts/notice.py`.

## Layout

| Path | What |
|------|------|
| `main.py`, `src/hazbrief/` | The server: `app.py`, `tools/`, `prompts/`, `resources/`, `config.py`, `models.py`, `utils.py`, `routes.py` |
| `src/hazbrief/evidence/`, `src/hazbrief/brief/` | The application, a client the server never imports: the evidence store, the labels, the page and the `hazbrief brief` command |
| `packs/` | The knowledge packs, plain JSON, with their schemas and build settings |
| `docs/briefs/` | 28 sample briefs, one per scenario, each with its test page, timeline and evidence appendix |
| `docs/evidence/` | The measurements and comparisons the documents and the test pages cite |
| `docs/stylebook/` | The writing rules the server serves as a prompt and a resource |
| `docs/submission/` | The pitch deck, the technical deck and the evaluation |
| `evidence/` | The recorded tool calls and upstream answers the sample briefs replay |
| `fixtures/` | Scenarios, recorded upstream answers and engine runs the tests replay ([`docs/FIXTURES.md`](docs/FIXTURES.md)) |
| `corpus/` | The source list (`sources.yaml`), the fetch log and the API catalog; the documents themselves are not here |
| `eval/` | Evaluation settings, findings and reports |
| `scripts/` | Build and check scripts; [`scripts/README.md`](scripts/README.md) says which run from here |
| `tests/` | The test suite |

## Origin

The server skeleton (`main.py`, `pyproject.toml`, `requirements.txt`, `Dockerfile`,
`manifest.yaml`, `server.json`, `.env.example`, `.github/workflows/ci.yml`,
`src/hazbrief/`, `tests/`, `eval/`, `deploy/`) is adapted from
[GSA-TTS/mcp-hackathon-template](https://github.com/GSA-TTS/mcp-hackathon-template)
at commit `6e5fb39b4de044de4f39950ded44fa128416f11a`, with the package renamed from
`example_server` to `hazbrief` and the example tool, prompt and resource removed.
The template is MIT licensed; its license is kept verbatim in
[`LICENSE-TEMPLATE`](LICENSE-TEMPLATE).

## License

The project's code, packs, scripts and documents are MIT licensed: [`LICENSE`](LICENSE), the
`license` field of `pyproject.toml`. Vendored code keeps its own license (Leaflet,
`src/hazbrief/brief/vendor/leaflet-1.9.4/LICENSE`). The source documents the packs are built
from keep their own terms (see [Data sources and attribution](#data-sources-and-attribution)).
[`NOTICE`](NOTICE) gathers every licence and notice in one file, each from its held record:
Leaflet's, the FGDC symbols', SLAB's and SCICHEM's (the engines are not included), NIST's, and
the terms of every public source.
