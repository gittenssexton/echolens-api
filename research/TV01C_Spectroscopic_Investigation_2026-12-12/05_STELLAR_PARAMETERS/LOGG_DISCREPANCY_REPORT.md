# TV01-C · Deliverable E — Surface-gravity discrepancy assessment

**Target:** TIC 4206066 = Gaia DR3 3220388198192519424 = StKM 1-561 · **Date:** 2026-12-12
**Inputs:** `stellar_parameter_inventory.csv`, `logg_discrepancy_tests.json`, `radius_scenarios.csv`
(all produced by `08_ANALYSIS_CODE/tv01c_analysis.py`).

## Status of the measurement being tested

The TRES value log g = 3.50 ± 0.25 is **reported, not verified**. ExoFOP could not be reached
from this environment, and no TRES spectrum is publicly available to refit. This report tests
whether that reported number can describe the star. It does not re-measure log g.

## Verdict

**The reported log g = 3.50 cannot describe the star that dominates the light of TIC 4206066.**
The parameters most consistent with independent evidence remain those of a cool main-sequence
dwarf: log g ≈ 4.6–4.7, R ≈ 0.58–0.65 R☉. Four independent lines of evidence agree. The most
likely explanation is a poorly constrained spectroscopic gravity, or an error in the record itself,
in a reconnaissance fit of a cool star. A blended spectrum is a minor alternative.

## Evidence

| # | Test | Result |
|---|---|---|
| 1 | Direct statistical comparison | TRES 3.50 ± 0.25 vs TIC v8.1 4.614 ± 0.114 (verified in the official SPOC Sector 32 FITS header): **4.05σ**. Against the preprint's empirical M and R (log g = 4.630): 4.5σ. |
| 2 | **Gaia distance + luminosity (decisive)** | At 35.62 pc the parallax error is only 0.06% (0.0014 mag in distance modulus). A 4250 K star with log g = 3.5 must have R = 2.1–3.6 R☉ for masses 0.5–1.5 M☉. It would emit **13–39×** the observed luminosity, making it **2.8–4.0 mag brighter** than observed, bolometrically and in a TESS-band blackbody approximation. Even at the +1σ log g (3.75) with M = 0.63 it would be 2.4 mag too bright. The observed Tmag is 9.68, so such a star would appear at Tmag ≈ 6.7. |
| 3 | Same luminosity, TRES temperature | If TRES's 4250 K is adopted at the fixed observed luminosity (0.098 ± 0.023 L☉), the radius becomes **0.577 R☉** and log g **4.66–4.76** for M = 0.55–0.70. The TRES Teff (1.4σ from TIC's 4010 K) is compatible with a dwarf. Its log g is not. |
| 4 | Stellar evolution | A ~0.6 M☉ star stays on the main sequence for roughly 30 Gyr (scaling t ≈ 10 Gyr·M^-2.5), longer than the age of the Universe. A star of this mass cannot yet be evolved. An evolved star at log g 3.5 would need roughly ≥ 1 M☉ and would be even more luminous (test 2). |
| 5 | Transit durations vs stellar density, conditional on both signals orbiting this star | Dwarf (TIC): A needs b ≈ 0.43 (geometrically common, 58% of transiting orbits); B needs b ≈ 0.88 (15%). log g = 3.5 star (ρ ≈ 0.04–0.05 ρ☉): A needs b ≈ 0.99 (3%) and B b ≈ 1.02 (grazing, ~1%). Both signals being nearly grazing has joint geometric probability of order 10⁻⁴ before accounting for correlated inclinations. This test only weighs plausibility, because impact parameters are free. |
| 6 | Observer's own classification | The same record (as reported) classifies the star as a **"Late K dwarf"**, which is internally inconsistent with log g 3.5. |

## Candidate explanations, ranked

1. **Weakly constrained spectroscopic gravity in a reconnaissance fit (most likely).**
   Single-order SPC-type fits of cool stars (Teff ≲ 4500 K) at S/N ≈ 33 are subject to
   Teff–log g–[M/H] degeneracy. The library and line lists are least reliable there, and the
   ±0.25 dex error may understate the systematic error. *Inference from general method behavior;
   not checked against TRES internals.*
2. **Record or transcription error** (for example 4.50 entered as 3.50). This cannot be checked until the
   ExoFOP row is read directly. The reported "Late K dwarf" class favors it slightly.
3. **Blended spectrum / unresolved companion.** A spectrum combining a dwarf with an unresolved,
   comparably bright light source of different gravity can bias a single-star fit. A *bound* giant is
   impossible: it would be far too luminous at 35.6 pc (test 2). A *background* giant within the
   TRES fiber (2.3″) and unresolved by Gaia would need to supply a substantial fraction of the optical
   flux. Gaia RUWE 1.21 (< 1.4) and astrometric excess noise 0.094 mas show no strong astrometric
   perturbation. No high-resolution imaging exists, so this remains possible but low in prior.
4. **Instrumental/processing limitation (low S/N, continuum placement).** This overlaps with (1).
5. **Incorrect catalog parameters (TIC wrong).** Disfavored. The TIC dwarf radius follows from the
   Gaia distance and photometry independently of spectroscopy, and the preprint's independent
   empirical relations agree (0.623 R☉).

## Consequences for EchoLens calculations

| Stellar model | R★ [R☉] | A (416 ppm) Rp [R⊕] | B (1016 ppm) Rp [R⊕] |
|---|---:|---:|---:|
| TIC v8.1 (adopted) | 0.648 | 1.44 ± 0.06 | 2.25 ± 0.21 |
| Preprint empirical | 0.623 | 1.39 | 2.17 |
| TRES Teff at fixed observed L | 0.577 | 1.28 | 2.01 |
| *TRES log g 3.5, M = 0.63 (rejected)* | 2.34 | 5.2 | 8.1 |
| *TRES log g 3.5, M = 1.0 (rejected)* | 2.95 | 6.6 | 10.2 |

The radii are undiluted, conditional on the host being TIC 4206066, and carry depth errors only. Any
extra diluting light makes them lower limits. **Recommendation:** keep the TIC dwarf model and
carry 0.58–0.65 R☉ as the radius systematic bracket. Do not propagate log g 3.5 into transit, orbit
or detectability modeling unless a verified, higher-S/N spectroscopic analysis reproduces it **and**
a source of extra light is identified.

## What would settle it

* Read the ExoFOP spectroscopy row and any attached CCF/plot for tag 1573, to confirm the number and
  any fixed-parameter flags.
* A second TRES spectrum (already requested) or an independent high-resolution spectrum with an
  analysis designed for cool dwarfs (e.g. SpecMatch-Emp-style empirical matching or a line-list fit
  with log g constrained by the parallax).
* High-resolution imaging (speckle/AO) to test for a bright unresolved companion.
