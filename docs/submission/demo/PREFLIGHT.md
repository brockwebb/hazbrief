# Before a demonstration

Run these from the root of the repository, after `uv sync --group dev`.

1. The Census key, `CENSUS_API_KEY`, works (the live population tools need it): `uv run python scripts/census_key_check.py` prints a line starting `key works`.
2. The start page's port is free: `lsof -nP -iTCP:8790 -sTCP:LISTEN` prints nothing. Otherwise stop that server with Ctrl-C.
3. A recorded brief opens, with no engine and no model call: `uv run hazbrief brief docs/briefs/csx-point-of-rocks-night/scenario.json --serve --replay --now 2026-10-26T12:00:00Z`. It serves http://127.0.0.1:8790/ and took 73.1 s to load when measured (`docs/evidence/hb192/live_load.tsv`). With `GOOGLE_MAPS_API_KEY` set the page draws Google's basemap; add `--no-google` for the open one.
4. For a live run, the start page opens: `uv run hazbrief brief --serve`.
5. For a live modelled cloud of a dense gas, the models image is present: `docker image ls hazbrief-models:latest` prints one row. The files that build it are not in this repository. Without it, use a recorded brief.

If a live run draws no cloud:

* A calm forecast (0 km/h) can draw none, by design. Pick a point that has wind, or choose `stated` weather with a direction, speed and basis.
* A light night wind can carry the cloud past the edge of the engine's domain. Open the recorded run instead, and say so.
* Rain does not stop the cloud. It is modelled dry, and the checklist says so.

Keep the EXERCISE banner, top and bottom, in view. The incident is invented.

If a page does not load, show the screenshots: `docs/submission/demo/csx_night_first_view.png`, `docs/submission/demo/csx_night_timeline.png`, `docs/evidence/hb192/csx_night_frame_60.png`, `docs/evidence/hb192/csx_night_frame_180.png`.
