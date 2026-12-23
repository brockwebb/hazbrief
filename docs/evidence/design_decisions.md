# Design decisions the conditions-of-use table rests on

The table on every brief's test page (`src/hazbrief/brief/conditions.yaml`) names these lines. Each states one design
decision by its number and date. The numbered lines are read by `hazbrief.brief.conditions`, so a row that names a
decision not listed here is refused.

- **hazbrief-mcp:HBD-375** (2026-11-12) SCICHEM (EPRI SCICHEM 3.4, commit 156625ef, built in the models image with eleven patches) is the engine for a dense release under classes A to D. It matches EPRI's own Intel build within 1 percent on the check case, and its dense-gas option runs. The licence is the BSD licence declared on EPRI's SourceForge page; the source repository holds no licence file.
- **hazbrief-mcp:HBD-444** (2026-11-16) Under the stable treatment SCICHEM is run at a 1.25 m vertical setting with the domain top at 250 m. The page states the setting as an approximation: areas at hour 1 are 0.83 to 0.91 of the finest run held, arrivals are within 360 s in the first hour and 720 s overall. No setting is converged, and every setting reads below the measured trials. No factor is applied to any concentration.
- **hazbrief-mcp:HBD-447** (2026-11-16) A level's planning area under the stable treatment is the moving cloud's area over the horizon, filled in the level's colour, together with SLAB's time-bounded area outside it, a dashed outline with no fill labelled as an extent check on one wind with no times. The two are told apart without colour.
- Jack Rabbit II model comparison (Mazzola et al.): held as `mazzola-2020-jack-rabbit-ii-17-dense-gas-models-manuscript`, the authors' revision manuscript of 12 August 2020, not the published article.
