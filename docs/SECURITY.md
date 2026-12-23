# Security considerations

This note describes the controls that exist, read from the code, and the ones that do not.
Section 9 lists what is not done. The system it describes is in [`ARCHITECTURE.md`](ARCHITECTURE.md).

## 1. Posture

The server answers questions about public federal data. It holds no personal data and no
credentials of its users. It writes nothing upstream and calls no model. Its one secret is the
operator's free Census Data API key. The main risks are therefore not disclosure. They are a
wrong answer presented as authoritative, a request that turns the server into a proxy or an
amplifier against the federal services it reads, and the operator's key leaking into a committed
file.

## 2. The trust boundary

**Inbound.** An MCP client calls seven tools, two prompts and three resources (`app.py`). Every tool
is annotated `readOnlyHint: true`. No tool takes a URL, a file path or a query string: a tool names
an API, and the origin comes from configuration (`config.py` `upstream_base_url`). Over HTTP, the
transport accepts any caller that can reach it, which by default is a caller on the same machine
(section 10).

**Outbound.** Every upstream call goes through one client (`utils.py` `fetch_json`,
`fetch_bytes`), which keeps the template's outbound boundary:

* The path must be relative. A scheme, a host, a query, a fragment, a leading slash, a `.` or
  `..` segment, or an encoded form of any of these is refused before a socket opens
  (`_validate_relative_path`, decoded up to three times).
* No redirect is followed, and no proxy or netrc is read from the environment (`trust_env=False`).
* A next URL named by a response (the NWS `points` response) is followed only under the same
  configured origin (`relative_to_origin`), so a response cannot steer the client.
* Every call has a timeout (`UPSTREAM_TIMEOUT_SECONDS`, 30) and a response size cap
  (`UPSTREAM_MAX_RESPONSE_BYTES`, 5,000,000), enforced while streaming.
* A failure becomes an `UpstreamServiceError` whose message carries no upstream text.
* A binary response of a media type not asked for is refused (`fetch_bytes`).

`tests/test_http_security.py` holds a regression test for each item, including metadata-service,
localhost, traversal and double-encoded paths.

**The server's six origins** (`config.py`): `api.weather.gov`, `api.census.gov`, `tigerweb.geo.census.gov`,
`carto.nationalmap.gov`, `hydro.nationalmap.gov`, `services.arcgis.com`. Each is an operator
setting; whoever sets the environment chooses them. `config.py` also holds the origins the brief
application reads (section 11 of `ARCHITECTURE.md`); no server tool calls those.

## 3. Secrets (DN-004)

* **One key.** `CENSUS_API_KEY` is the only credential the server reads (`config.py`; the
  unused healthdata.gov token setting was removed by HB-95). No other key is required (DN-001 section 4
  invariant 3).
* **Layered dotenv.** Precedence, highest first: an exported variable, the repository's `.env`,
  then an optional second dotenv file outside the repository (the path in `HAZBRIEF_MASTER_ENV`, or
  the default in `config.py`). A blank value is ignored, so a
  copied `.env.example` does not hide a key held there. A path named by `HAZBRIEF_MASTER_ENV` must
  exist, or the server stops at import. `tests/test_config_layering.py` checks the precedence in a
  fresh interpreter per case.
* **Not committed.** `.gitignore` excludes `.env`.
  `.env.example` names both credentials, blank, and the settings an operator usually sets, with
  their defaults. It holds no credential value.
* **Not in the container.** `.dockerignore` excludes `.env`, and the Dockerfile copies no dotenv
  file. The second dotenv file lives outside the repository, so no build context holds it. A container
  receives only the variables `.env.example` names, by `docker run --env-file` or the platform's
  secret store.
* **Not in a fixture.** A recorded exchange is stored under its url with `key` and `$$app_token`
  removed (`public_url`), keeps only the User-Agent and Accept request headers, and is refused if
  any configured secret value appears anywhere in the record (`_write_exchange`). The urls that tool
  outputs return in their query records are the same stripped urls.
  `test_a_key_parameter_never_reaches_the_file` and
  `test_a_configured_secret_in_a_response_is_not_recorded` cover this.
* **Not in an error.** No error message carries an upstream body or a request url with its key.
* **Not in an evidence record** (HB-39 to HB-42). The application's store (`src/hazbrief/evidence/`)
  holds, per MCP call:
  * the response body;
  * the tool's parameters;
  * the call's times, the server's version and surface hash, and the catalog sources.

  It is local: the working store `evidence/store/` is gitignored. Only the two seeds are committed,
  `evidence/seed/` (built from the already committed exchanges, whose urls carry no key) and
  `evidence/seed_calls/` and `evidence/seed_briefs/` (calls made in replay with a placeholder key).

  The Google Maps key (HB-45) is the application's, never the server's: it is read by
  `src/hazbrief/brief/settings.py` alone, and no server module names it.
  It is a browser key and is written into a brief the CLI builds with it, so it is restricted by HTTP
  referrer in the Google Cloud console. The committed briefs are built with `--no-google`, so none carries a key.

  No key reaches a record by construction:
  * the server reads `CENSUS_API_KEY` from its own environment, and no tool takes it as a parameter;
  * the client records parameters and responses, never the environment it hands the server.

  `write_record` also refuses, before writing anything, a record or entity in which a configured
  secret value appears, as `_write_exchange` does. The secret values are the operator's settings and
  the key in the environment the client passes. The test is `tests/test_evidence_store.py`
  `test_a_record_holding_a_configured_secret_is_refused_and_nothing_is_written`.

  A scan of the stores, `fixtures/evidence/` and `docs/briefs/` for the
  configured key found none, and no recorded url carried `key=` (HB-42).

## 4. Input validation

* **Pydantic at the boundary** (`models.py`). Every tool input model sets `extra="forbid"`. Strings
  are length-bounded (a material name at most 200 characters, a placard at most 60), coordinates
  and wind are ranged, times must carry a UTC offset, and `IncidentInput` requires exactly one of
  `material`, `placard` and `guide_number`.
* **One parse, no repair.** An object sent as a JSON string is parsed once, and the output says so
  (`ToolInput`, `json_string_notices`). Malformed JSON is rejected with where it stops; a string of
  a string is not parsed twice.
* **No guess.** An input the ERG cannot answer returns `error` with a `hint`, never a nearest match
  presented as the answer (`incident.py`, `material_response_guidance.py`). An unresolved load
  (a name under several ID numbers, a placard several rows match) is drawn once per candidate,
  with the largest marked governing, as the ERG directs (ERG 2024 PDF p. 9).
* **GeoJSON footprints** (`PopulationInput`, `FacilitiesInput`, `ReceivingInput`) are typed as
  `dict` and read by `geo.footprint_shape`, which accepts polygons only and repairs an invalid ring
  with `make_valid`. Their area and number of vertices are bounded before any upstream call (section 10).

## 5. Tool result size

A tool result over the client's cap never reaches the model (LN-07 F1: Claude Code caps a tool
result at 25,000 tokens by default). `build_ics_201` defaults to `response_format: concise`, which
fits that cap. `detailed` with `block` returns the full receipts one part at a time; `detailed` without `block`
is the whole form, 60,000 to 100,000 characters, which is over that cap (`Ics201Input.block`). The SVG sketch is
opt-in (`include_map_svg`), and its description says it goes over the cap. The other tools return
their structured outputs whole. Inbound, each upstream response is capped at 5 MB (section 2).

## 6. What the model never decides

DN-001 section 4 invariant 2: the model narrates; it never decides what is alarming.

* No model runs inside the server. Flags are rules in `packs/flag_rules.json`, each with its ERG
  source, fired by a predicate over tool values (`flags.py`). A rule whose inputs are missing does
  not fire and names them.
* Every ICS 201 sentence is a template filled from a tool output value, or an ERG sentence quoted
  from a pack, with receipts. A sentence of Blocks 5, 7 or 10 without one fails the build
  (`tools/build_ics_201.py`, `ics201.py`).
* Every distance traces to an ERG pack cell. The harness checks this over every output it can
  enumerate (LN-05 part A item 5). The server has no dispersion model and no interpolation. The
  brief application, a separate client, does draw a modelled cloud and labels it (ARCHITECTURE
  section 11).
* Packs are verified at startup by sha256 and schema (`packs.py`); an altered pack stops the
  server.
* The Incident Commander's blocks (2, 8, 9 and the signature) are left blank, and Block 7 leaves
  the choice between evacuation and shelter-in-place to the Incident Commander (SB-STR-06).

The agent evaluation (LN-07) measures what a client model does with these outputs. That is
outside the server's control. The server's part is that every value it returns carries its source.

## 7. Build-time controls

* **The fetcher** (`scripts/fetch_allowlisted.py`). The host must be on `corpus/allowlist.txt`,
  compared exactly, before any socket opens. The same check runs on every redirect hop and on the
  `robots.txt` read. `robots.txt` is read first and obeyed (RFC 9309); `Crawl-delay` is honoured; 429
  and 503 back off within a bound. Each document is a checkpointed unit with an fsynced log row.
  `scripts/fetch_lodes.py` and `scripts/fetch_cms.py` use the same client.
* **Corpus binaries** in `corpus/raw/` are not committed; provenance is url plus sha256.

## 8. Continuous integration

`.github/workflows/ci.yml` runs `ruff check`, `ruff format --check` and `pytest tests/`. It has no
push, pull request or schedule trigger (HB-85): a person starts it from the Actions tab. Its job
token can only read the repository. It does not run a dependency vulnerability audit, a secret
scanner or static security analysis. The actions are pinned by commit sha, with the release in a
trailing comment (`actions/checkout` v4.4.0, `astral-sh/setup-uv` v4.2.0). uv is pinned to 0.10.7,
the version the Dockerfile pins, and the install uses the lockfile (`uv sync --locked`).
`tests/test_workflows.py` holds the trigger, the token's permission and the uv version.

## 9. What is not done

| Not done | Available? | Enabled here? |
|---|---|---|
| **Authentication on the HTTP transport.** `/mcp`, `/health` and `/version` answer any caller. | FastMCP 4.1.1, the locked version, ships auth providers (`fastmcp/server/auth/`). | No. `app.py` passes no `auth`. |
| **Rate limiting.** No limit per caller or per tool. | FastMCP 4.1.1 ships rate-limiting middleware (`fastmcp/server/middleware/rate_limiting.py`). | No. |
| **Audit log of tool calls.** The server writes no log of who called what. | FastMCP 4.1.1 ships logging middleware. | No. The package has no logging calls. |
| **TLS.** The server speaks plain HTTP; TLS would be a host's or a proxy's. | Not in the server. | No. |

The HTTP transport binds `127.0.0.1` by default (`MCP_HOST`); the container widens it inside its
own network namespace and is published on the host's loopback only (section 10).

**In place.** A caller's footprint is bounded (section 10). The image runs as a non-root user
(`hazbrief`, uid 10001). It installs from `uv.lock` with `uv sync --locked`, and copies uv's image
pinned by version and digest. `requirements.txt`, which buildpack hosts install from, is the
lockfile's export and names `shapely`. The image holds the CMS and LODES caches
(ARCHITECTURE section 10, D-11). `tests/test_requirements.py` checks the requirements file.

## 10. The HTTP route's exposure (HB-89)

The route is for local use only: it has no authentication, and nothing depends on a hosted
endpoint. As it now is:

* **No published remote.** `server.json` lists no `remotes`, and no deployment is recorded. The registry entry
  describes the repository alone.
* **`server.json` names no package and no remote, and the registry does not require either.** It
  validates against the 2025-09-29 registry schema its `$schema` names, and against the newest
  HB-95 found, 2025-12-11 (`docs/evidence/hb95/server_json_validation.txt`). Both schemas make
  `packages` and `remotes` optional. The registry's server.json reference says so of an entry
  with neither: "For MCP servers that follow a custom installation path or are embedded in
  applications without standalone packages, use the `websiteUrl` field to direct users to setup
  documentation". Its example carries only `name`, `description`, `websiteUrl` and `version`
  (`docs/reference/server-json/generic-server-json.md`, "Server with Custom Installation Path").
  The publisher guide asks for `remotes` only of a remote-only server: "Your `server.json` must
  include a `remotes` entry and can omit `packages`" (`docs/modelcontextprotocol-io/quickstart.mdx`,
  "Remote-only servers"). The registry's validator (`internal/validators/validators.go`) checks
  each package and remote it is given and requires neither. All three are from the
  `modelcontextprotocol/registry` repository's main branch, read 2026-11-04 (HB-100). No entry has been submitted, so the registry's other
  publish-time checks (the namespace login, the schema version it accepts) have not been run on
  this one.
* **Local by default.** Both HTTP paths in `app.py` (`PORT` or `DATABRICKS_APP_PORT`, and
  `MCP_TRANSPORT=streamable-http`) bind `MCP_HOST`, default `127.0.0.1`. The container sets `MCP_HOST=0.0.0.0` inside its
  own network namespace, which a published port needs, and the README publishes it with
  `-p 127.0.0.1:8080:8080`, so the host's other interfaces do not carry it. `.env.example` leaves
  `MCP_HOST` unset, a comment stating its default of `127.0.0.1`: a value there would reach the
  container through `--env-file` over the image's `0.0.0.0`, and the published port would reach
  nothing (Issue `260116a9`, HB-197).
* **Host and Origin checked.** Every HTTP run passes `host_origin_protection=True` to fastmcp
  4.1.1, its strict mode (`fastmcp/server/http.py` `HostOriginGuardMiddleware`): a request whose
  `Host` is not `127.0.0.1`, `localhost`, `::1`, the bound host or a name in `MCP_ALLOWED_HOSTS`
  gets 421, and a browser `Origin` that does not match gets 403. A web page cannot reach a local
  server by DNS rebinding (L3-7). `MCP_ALLOWED_HOSTS` is empty by default.
* **Masked errors.** `FastMCP(..., mask_error_details=True)`: an exception a tool raises reaches
  the client as a generic message, never its text, so no path, key name or stack frame leaves the
  server (L3-5). A tool's expected failures are returned values with `error` and `hint`; the
  missing `CENSUS_API_KEY` still returns its signup URL (DN-003 section 1). A zone that crosses the
  antimeridian is one of those returned errors (`protective_action_footprint._drawn`), and the
  LODES and CMS file errors name a file and a setting, not a directory.
* **Bounds on a caller's footprint** (L3-2), refused before any upstream call
  (`geo.footprint_shape`) and returned by `population_at_risk` and `facilities_in_footprint` as
  `error` and `hint`:
  * area: `MAX_FOOTPRINT_AREA_KM2`, 381 km2, the disk of the ERG 2024's largest Table 3 protective
    action distance (11.0 km; pi x 11.0^2 = 380.1). The largest footprint the server draws is
    under 132 km2;
  * vertices: `MAX_FOOTPRINT_VERTICES`, 4,096; the server's own footprints have fewer than 400;
  * pages per layer: `max_features_per_layer`, 50,000 features, in `population_sources.yaml`
    (TIGERweb) and `facilities_sources.yaml` (`arcgis`); a layer's query reads at most
    ceil(50,000 / page size) pages and then stops with `PageCapExceeded`. Each file states the
    derivation.

**Deferred.** The geodesic area and shapely work still runs inside the tools' `async` functions
rather than under `anyio.to_thread.run_sync` (the review's L3-2 fix names it). With one local
caller and the bounds above it blocks nobody; it matters once a hosted route serves concurrent
callers.

**What the hosted route needs before `remotes` returns to `server.json`:**

1. Bearer authentication from the locked fastmcp (`FastMCP(..., auth=...)`, a verifier from
   `fastmcp/server/auth/` fed by a new token setting), with startup failing over HTTP when the
   token is empty (review L3-1).
2. Rate limiting per caller and per tool from `fastmcp/server/middleware/rate_limiting.py`, with
   limits in `config.py`, since every `population_at_risk` call spends the operator's Census key.
3. `MCP_ALLOWED_HOSTS` set to the deployment's host name, and `MCP_HOST` widened only there.
4. The bounds' geometry work moved off the event loop (Deferred, above).
5. A recorded deployment (the `cf push` or equivalent, with its date) and a check that the URL in
   `remotes` answers, before the entry is written (review L6-5).

## 11. The dense-gas engines (HB-111)

SLAB and SCICHEM run in an image of their own, `hazbrief-models`, which only the brief application's
clients call (`src/hazbrief/brief/dense_gas.py` and `scichem.py`). The image, its build files and
the engines are not in this repository. The recorded runs in `fixtures/evidence/` are their outputs.
ARCHITECTURE section 11 says what a brief draws without the image.

* **How the client runs an engine.** Once per run, as `docker run --rm -i --network none --pull
  never hazbrief-models`: no network, no port, never fetched from a registry, and removed when the
  engine exits. `HAZBRIEF_SLAB_BIN` runs a local SLAB binary instead, as a subprocess with the
  user's own rights; whoever sets it chooses what runs.
* **The server image holds none of it.** `.dockerignore` leaves `deploy/` and
  `src/hazbrief/brief/` out of the server's build context.
* **SLAB's licence.** SLAB is not a US Government work. `SLAB.FOR` lines 1 to 20 hold "(C)
  Copyright 1990 the Regents of the University of California. All Rights Reserved." The work
  was produced under DOE sponsorship, and "The Government retains certain rights therein." The
  program may be copied and distributed, or included in another program, on two conditions:
  "1. No fee may be charged for copying or distributing the SLAB program or any part thereof.
  2. The SLAB program may not be distributed, in whole or in part, as part of any commercial
  product." It is "provided 'as is'" (HB-106). No SLAB source file is in this repository.
* **SCICHEM's licence (HB-167).** The recorded SCICHEM runs were made with EPRI's SCICHEM 3.4
  (SCIPUFF inside), built from EPRI's repository at commit `156625ef` with eleven patches. EPRI's
  SourceForge project page declares it "BSD License" (corpus document
  `epri-dispersion-sourceforge`, retrieved 2026-10-29, sha256 `99bfc48a`). The repository itself
  carries no licence file and no licence text, so no holder or terms are reproduced.
  `deploy/models/scichem/NOTICE` holds that declaration, the copyright lines the compiled source
  states, the CMAQ header, and the rights notice SCICHEM's two manuals carry (theirs, not the
  code's).
* **Why not the Python port.** HB-111 Part 0 ran `slabx` 1.0.7 (MIT; a reimplementation that
  ships no SLAB code) on the same four cases. Its concentrations differ from the Fortran's by
  more than DN-020 ADDENDUM-00's 5 percent: on PR4 (chlorine) by up to 24 percent within 46 m. It is not a dependency.
