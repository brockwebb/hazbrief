# HB-155: the siting and radius requirements, one per line

Each line is a requirement or a design decision, with its date and the Issue that records it.
`packs/src/siting_rules.yaml` cites S1 to S4 by number. "The operator" is the person using the software.

S1. Three points are required on the map: command post, triage and staging. Each is suggested automatically, and the operator can set a new point for each. This replaces the siting clause of hazbrief-mcp:HBD-265 and makes HB-145's optional triage_point the override, not the only path. (Issue 2924654f item 1, 2026-11-09)
S2. Candidate sites for those points are places with space and road access: parking lots, shopping centres, schools and other public buildings, a nearby hospital, a fire or police station with parking, a highway weigh station or rest area. The first list was an assumption, so the candidate rule needs a held source. (Issue 2924654f item 2; Issue b8a3b913 item 3, 2026-11-09)
S3. The suggested points are an initial solution so responder transit time can be computed; they are recomputed when a point moves. (Issue b8a3b913 item 4, 2026-11-09)
S4. The suggested points are the endpoints of the drive-time routes, so the triage or command-post point is an important point on the map. (Issue 2924654f item 3; Issue 0ccfb43c item 2, 2026-11-09)
S5. The nearby-services search gives awareness of everything in the area, not only the nearest three: a default radius of about 20 miles, which the reader can narrow or widen. S9 sets the later default. (Issue 96263e67 item 2, 2026-11-10)
S6. The search extends past the default until at least one of each class is found; in a sparse area that may mean 50 miles or more. (Issue 96263e67 item 3, 2026-11-10)
S7. The reader may be new to the area and cannot be assumed to know where anything is. (Issue 96263e67 item 4, 2026-11-10)
S8. At the first map view, zooming out a little must not leave the symbols missing and the reader unsure what else is there. (Issue c0ea2d82 item 1, 2026-11-10)
S9. The default area radius is 10 miles, widened as needed to find fire, rescue, police and hospitals. Project default; no published basis held. (Issue c0ea2d82 item 2, 2026-11-10)
S10. Traffic is shown to get responders onto the scene and people out, so it is local too: the traffic radius and the responder radius are paired by default and may be tuned independently. The pairing and its reason are a design consideration. (Issue c0ea2d82 item 3, 2026-11-10)
S11. Data is acquired in two stages: what the display needs first, then the wider data, and anything beyond on demand. (Issue c0ea2d82 item 4, 2026-11-10)
