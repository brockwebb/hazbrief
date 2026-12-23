# hazbrief: known limits and future work

The numbers are kept from a longer list, so some are missing.

## Known limits

- **L1. Under a stable class, SCICHEM is below every measured trial arc and is not converged.** By a factor of 3.5 on
  average over 8 arcs at 212 to 800 m; the cause is not traced. SLAB is within a factor of two on the same arcs.
  (`docs/evidence/hb176/statistics.tsv`; `docs/evidence/hb187/q2_convergence.tsv`)
- **L2. By day, SCICHEM is below every trial arc, and on Goldfish the shortfall is not its layer.** By a factor of 2.66
  over 11 arcs at 300 to 3,000 m, scored as its authors score a peak. (`docs/evidence/hb185/statistics.tsv`)
- **L3. Held field trials not run: daytime, instantaneous, passive and Jack Rabbit II.** Trial 7 of Jack Rabbit II has
  been run since; trials 1 and 6 have not. (`docs/evidence/hb176/trials.tsv`)
- **L4. Night clouds leave the engine's domain, so reach and residents are lower bounds.** The page says "at least".
  No held evaluation of either engine goes past 5 km. (`docs/evidence/hb189/levels.tsv`)
- **L5. A day-start brief's SLAB check reads its daytime class**, even where the release runs into a stable night.
  (`docs/evidence/hb189/levels.tsv`)
- **L6. The moving cloud's status line mid-run is seen only in a live run.** A replay hands over every frame at once.
  (`docs/evidence/hb192/frames.tsv`)
- **L7. Twelve reoriented briefs await a live recording for population and facilities.** Those sections say that no
  answer is recorded. (`docs/evidence/hb133/section_states.tsv`)
- **L8. Google traffic draws only on a page served with a key, and the key is refused on localhost.** On
  http://127.0.0.1:8790/, where the brief is served, a key draws the Google basemap and Google's traffic layer switches on there (docs/evidence/hb210/traffic_on.png). A key's allowed
  sites are set in the Google Cloud console.

- Evidence: `docs/evidence/hb210/key_check.tsv`; `docs/evidence/hb210/traffic_on.png`.

- **L11. A night brief counts residents in the modelled area beyond the places it names.** Places outside the recorded
  extent are counted, not listed. (`docs/evidence/hb189/levels.tsv`)
- **L17. A release under one minute is modelled as one minute, which lowers the peak near the source**, by 10 to 21
  percent at 0.2 km on Jack Rabbit II Trial 7. (`docs/evidence/hb206/trial7_scores.tsv`)
- **L18. A live brief draws no census block, rail line or other shape read from a source's answer.** The counts are
  right; only the shapes are absent, and the page says why.

## Future work, not built

- **F1.** Evaluate the dense cloud on Jack Rabbit II trials 1 and 6 against the benchmark requirement (Trial 7 is run)
- **F2.** A third dispersion engine, exploratory (cut 2026-11-15)
- **F4.** An optional finest-setting replot after triage, with its wait stated
- **F9.** Where a live brief's assembly time goes
- **F10.** A finer frame mesh for the closest first views
- **F12.** Uncertainty zones around the cloud: an ensemble or a variance model
- **F13.** Evacuation and shelter-in-place procedure as linked knowledge
- **F14.** A worst-case scenario builder, perhaps a top-five list for exercises and planning.
- **F15.** Occupancy from a place's own calendar and schedules
- **F16.** Smoke from a fire (VSMOKE)
- **F17.** Subscription traffic providers (511, NPMRDS)
- **F18.** Live responder positions and alerting a responder in the path
- **F19.** Display refinement in design sessions with responders
- **F20.** A knowledge graph over hazmat response laws, regulations and policies
- **F23.** The timed decision view on the brief page
- **F24.** One population layer on the brief page
- **F25.** Times on SLAB's area, and DN-028 ADDENDUM-14's "no times" wording
- **F26, F27.** A first responder's table of suggested actions, and its review by a practising incident commander
- **F28, F29.** Traffic cameras on the brief map, and video or credentialed camera feeds
- **F30.** SCICHEM run with precipitation (wet deposition and washout), and tested
