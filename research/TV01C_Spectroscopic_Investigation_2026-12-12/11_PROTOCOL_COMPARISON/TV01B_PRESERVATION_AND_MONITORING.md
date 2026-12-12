# TV01-C · Phase H — TV01-B protocol preservation and Sector 110 monitoring

## Preservation statement

* No TV01-B document, frozen ephemeris, threshold, exclusion criterion or decision rule was read
  for editing, modified or overwritten. The located canonical document ("TV01-B — TIC 4206066
  Independent Replication Protocol v0.1", Drive ID `10WDv42CDFtaNVSEzT3HftlSqwiF4BoAnZJC8iAoJC_g`,
  2026-10-12) was left untouched. The connector also reports it as not editable.
* "TV01-C" is an administrative label. Nothing here amends TV01-B.
* The ephemerides used for phase calculations are the published preprint values, used read-only.

## Monitoring check, 2026-12-12

| Product | Location checked | Result |
|---|---|---|
| Sector 110 SPOC 2-min PDCSAP light curve | MAST S3 mirror `tess/public/tid/s0110/` | **Not present** (empty prefix) |
| Sector 110 target-pixel file | same | Not present |
| Sector 110 DV report | same prefix | Not present |
| MAST portal / holdings page | unreachable from this environment | Not checked |

The S3 mirror may lag the portal, so this is not proof of non-release. A re-check from an
environment with MAST access is required. The first qualifying product has therefore not been
retrieved or preserved by TV01-C.

## Proposed (not adopted) observations for review

1. If a verified TRES log g remains discrepant after a second epoch, request an independent
   cool-dwarf spectroscopic analysis before any change to stellar priors used in TV01-B. Any change
   to TV01-B inputs must be submitted separately for review.
2. Add a note to the TV01-B record that signal B's published duration (1.66 h) against the dwarf
   T14,max (3.16 h) implies b ≈ 0.88 if on-target. This is a context note only, not a rule change.
