# TV01-C · Deliverable F — Stellar companion and host assessment

## Evidence inventory

| Evidence | Value | Constraint |
|---|---|---|
| Gaia DR3 RUWE / astrometric excess noise | 1.2143 / 0.0935 mas (EchoLens-reported) | Below the common 1.4 single-star threshold. Mildly elevated values are compatible with a single star; a faint or wide companion is not excluded. |
| Gaia non-single-star catalogue | no two-body row (EchoLens-reported) | No Gaia orbital solution. Weak constraint at P = 3–11 d for a faint companion. |
| Nearest Gaia source | 3220388296975929984 at 11.08″, T = 18.13, discrepant parallax and proper motion | **Not physically associated** (different distance and motion). Projected neighbor only. Max 418 ppm at equal aperture capture: can mimic A (416 ppm) and **cannot** produce B (~1000 ppm) unless its aperture capture is ≥ 2.2× the target's. |
| Other neighbors | TIC 4206077 (43.5″), 4206064 (50.3″), 4206073 (54.1″), 4206059 (56.0″); T ≈ 16.3–17.1 | Could reach 1.1–2.2 ppt in total eclipse. They lie 2–3 TESS pixels away; a PRF-based test is required. |
| High-resolution imaging | none on ExoFOP as of Nov 20 (no update possible today) | Unresolved companions within ~1″ remain unconstrained. |
| Ground photometry | LCO Siding Spring 1-m, 2026-11-12, full B window, ExoFOP record 45318; no public frames or verdict | Should resolve 11″. Requires data access. |
| TRES recon (reported) | Single-star SPC fit; vsini 2 ± 2 km/s; no SB2 statement available | See below. |

## Spectroscopic constraints from the TRES report (conditional on its correctness)

1. **Rotation vs tidal synchronization.** If signal A (3.18 d) were a stellar-mass companion
   eclipsing *this* star, the primary would be expected to rotate synchronously at
   v_eq ≈ **10 km/s** (R = 0.62–0.65 R☉), with sin i ≈ 1 for an eclipsing geometry. The reported
   vsini 2 ± 2 km/s is ~4σ lower, and 10 km/s broadening would be resolvable at R ≈ 44,000.
   **This disfavors an on-target, synchronized short-period stellar binary for A.** It says nothing
   about an EB on a *different* star blended in the aperture. For B (11.13 d) the synchronized
   speed is only ~3 km/s, consistent with the reported vsini, so no constraint follows.
2. **Luminous companions.** A bound evolved companion is excluded by the luminosity budget (see the
   log g report). A bound M-dwarf companion contributing ≲ 10–20% of the optical flux would not be
   visible in a single recon spectrum at S/N 33 and is not excluded.
3. **Double-lined signature.** Without the CCF this cannot be assessed. One spectrum near B
   quadrature is the right epoch to reveal an SB2 if the companion is bright and on the B period,
   because the line separation is maximal there. The absence of a reported second component is weak
   evidence against a bright B-period SB2.

## Competing host hypotheses (current standing)

| Hypothesis | A (3.18 d, ~416 ppm) | B (11.13 d, ~1000 ppm) |
|---|---|---|
| Planet transiting TIC 4206066 | Viable | Viable (requires b ≈ 0.88 for the dwarf density, or eccentricity, or a host other than the target) |
| EB on TIC 4206066 itself | Disfavored (no secondary/odd-even; vsini vs synchronization) | Testable by the requested phase-0.75 RV |
| 11″ neighbor (unbound) EB | **Open** (equal-capture ceiling 418 ppm) | Disfavored (needs ≥ 2.2× relative aperture capture) |
| 43–56″ neighbors | Open pending PRF/centroid analysis | Open pending PRF/centroid analysis; LCO frames decisive |
| Unresolved bound companion hosting the signal | Open | Open; needs high-resolution imaging plus RV |

Projected proximity is **not** treated as evidence of a bound companion anywhere in this assessment.
