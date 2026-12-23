# HB-102 step 6: prior art for a port, on PyPI

**What was searched.** PyPI's full project list (920,772 names, as of 2026-10-21) was matched on 2026-11-04 against
`slab, degadis, densegas, dense-gas, dense_gas, heavygas, heavy-gas, heavy_gas, hegadas, hegadis, gasdispersion,
gas-dispersion, gas_dispersion, britter, aloha-, pyaloha, denz, dispersion-model, airdispersion`. There were
**345 hits**. The six project pages worth reading were read in a browser on
2026-11-04 and 2026-11-06, and degadisx's repository files on 2026-11-06. Nothing was installed.

## What was found

**Two real port leads, by the same author (Ugwiyeon Lee, PyPI `lyullee`), both released
2026-09-12, both MIT:**

- **`degadisx` 0.1.4, "A Python reimplementation of EPA DEGADIS 2.1"** (`pypi-degadisx`;
  repository files `degadisx-readme`, `degadisx-reproduction`, `degadisx-license` and
  `degadisx-pyproject` at commit `35ffd39b`, which is tag `v0.1.4`). Development Status 4 - Beta.
  Its reproduction claims (`docs/evidence/hb107/degadisx.md`):
  - It covers the ground-level steady and transient routes, the pressurised jet, the deck readers
    and the bridge.
  - It replayed the five EPA examples HB-102 ran (B9, B9 transient, EX1, EX2, EX3). The steady and
    jet cases reproduced "all non-timestamp listing lines". B9 transient had "eight differences
    confined to seventh-significant-digit numerical formatting". That is the same order as
    HB-102's 8.1e-7.
  - Python against its source-built Fortran: about 1e-6 on profiles. "Some full-driver
    concentration outputs differed by up to about 3%."
  - "These are reproduction checks, not experimental validation."
  - **It does not mention the `/ERROR/` COMMON padding or `EPSILON`** that HB-102 found. It names
    no compiler or source edit for its reference build.
- **`slabx` 1.0.7, "A Python reimplementation of the SLAB dense-gas dispersion model, verified
  against the original and evaluated against field and wind-tunnel trials"** (`pypi-slabx`;
  repository https://github.com/lyullee/slabx, concept DOI 10.5281/zenodo.22023625).
  Development Status 5 - Production/Stable. Its page states:
  - **Against the original Fortran:** the five decks of the manual agree "to 0.05–1.48 % on every
    cloud variable". A random differential test over 108 decks gives a median difference of
    0.09 % on temperature and 0.67 % on concentration.
  - **Against measurements:** 38 field and wind-tunnel trials. On the ten LNG trials it "passes
    all five Chang–Hanna criteria (FAC2 0.90, MG 1.25, NMSE 0.12)".
  - **Its limits:** a `LIMITATIONS.md` names a runaway for dense, low-momentum releases, an
    over-strong stability response and a hard-coded reference height.
  - Its repository's `VALIDATION.md` and `LIMITATIONS.md` were not read.

**Ruled out by their own pages (not the dense-gas model):**

| package | version, released | summary on the page |
|---|---|---|
| `slab` (`pypi-slab`) | 1.8.2, 2025-08-11 | "Tools for generating and manipulating digital signals, particularly sounds" |
| `pyslab` (`pypi-pyslab`) | 0.1.0, 2021-02-14 | "Play Your Sudoku Like A Boss" |
| `pyslabs` (`pypi-pyslabs`) | 0.1.7, 2022-01-17 | "Pure Python Paralle I/O" (sic) |
| `slabs` (`pypi-slabs`) | 1.0.3, 2026-04-30 | "Automated network lab provisioning on GCP with containerlab and netlab" |

So of the six pages, **two are ports and four are not.**

**By name only:**
- No name contains `densegas`, `heavygas`, `hegadas`, `hegadis`, `britter`, `gasdispersion` or
  `airdispersion`.
- `slabkit`, `slab-cli`, `slab-utils` and `slabdip` are still unread, not ruled out.
- The `aloha-*` and `denz` hits are judged unrelated by name alone (`aloha-api`,
  `django-aloha-editor`, `gym-aloha-dummy`, `slotted-aloha-simulator`, `cadenza`, `denzel` ...).
  The `denz` term was too broad: it matches "cadenza".

Not searched: GitHub, conda-forge, Julia's General registry and the literature. "No other port found" is therefore claimed only for PyPI project
*names*. PyPI package *contents* and other registries were not searched.
