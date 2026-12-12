# TV01-C · Executive scientific report — TIC 4206066 spectroscopy and host-star verification

**Snapshot:** 2026-12-12 · **Executed by:** Claude (Claude Code cloud session). The commission was
addressed to "ChatGPT Work"; the project director handed it to this agent, which acted as the
TV01-C spectroscopic investigator. · **Status:** partial. Every independent investigation that
could proceed is complete; data dependencies are listed below.

## What the new observation establishes

1. **The December 7 TRES record is reported but not yet verified.** ExoFOP, MAST portal, Gaia,
   SIMBAD, VizieR and Zenodo were unreachable from this environment. A web search found no
   independent trace of the record or of any public TRES spectrum. No spectrum was analyzed, and
   nothing in this report should be read as a new spectral measurement.
2. **The star is a cool main-sequence dwarf. The reported log g = 3.50 cannot describe it.** The
   official TESS Sector 32 FITS header (TIC v8.1, read directly) gives Teff 4010 K, log g 4.614,
   R 0.648 R☉, Tmag 9.68. A star with log g 3.5 at the precisely known Gaia distance (35.6 pc) would
   be about **3 magnitudes (13–39×) brighter** than observed. A 0.6 M☉ star cannot have evolved
   within the age of the Universe. The observer's own label is "Late K dwarf". The most likely
   explanations are a weakly constrained reconnaissance gravity or a record error. See
   `05_STELLAR_PARAMETERS/LOGG_DISCREPANCY_REPORT.md`.
3. **The TRES temperature (4250 K) is compatible with a dwarf.** At fixed observed luminosity it
   implies R ≈ 0.58 R☉ instead of 0.65 R☉. That shrinks the conditional planet radii by ~11% (A
   1.28–1.44 R⊕, B 2.0–2.25 R⊕) and leaves irradiation and nightside calculations unchanged.
4. **The single velocity, 11.556 km/s, constrains no orbit.** Its value depends on comparison with
   Gaia DR3 and LAMOST MRS mean velocities, which this environment could not retrieve.
5. **The follow-up request almost certainly targets the 11.13-day candidate (inference).** On the
   night of Dec 7 the star was at phase 0.21–0.23 of the 11.13-d ephemeris (quadrature). "Phase
   0.75" is the opposite quadrature, which gives the maximum velocity lever arm for detecting a
   stellar or brown-dwarf companion (expected ≥ 3 km/s peak-to-peak for ≥ 13 MJ). The next
   observable B phase-0.75 instants from FLWO are **2026-12-13 05:19 UTC** and **2026-12-24
   08:30 UTC**.
6. **A spectroscopic hint against a short-period binary on this star.** If the 3.18-day signal came
   from a stellar companion eclipsing this star, tidal synchronization would spin it to ~10 km/s.
   The reported vsini of 2 ± 2 km/s disfavors that at ~4σ, conditional on the TRES number. It does
   not address eclipsing binaries on neighboring stars.

## What remains unknown

* Whether either dip occurs on TIC 4206066. The 11″ unbound neighbor could still mimic A (≤ 418 ppm)
  but very unlikely B. More distant neighbors are untested at PRF level, and the LCO Nov 12 frames
  remain unobtained. No high-resolution imaging exists.
* Whether the star has a stellar-mass companion. This awaits the phase-0.75 TRES epoch and the
  Gaia/LAMOST RVs.
* Whether a Sector 110 SPOC 2-minute product has been released. None was on MAST's S3 mirror today.
* Signal B's 1.66 h duration requires a fairly high impact parameter (b ≈ 0.88) on a dwarf of this
  density. That is plausible but should be checked in Claude's Sector 110 fits.

## Precise remaining dependencies (in priority order)

1. ExoFOP spectroscopy row and attachments for tag 1573, plus the status of the second visit.
   Needs exofop.ipac.caltech.edu access.
2. Gaia DR3 `radial_velocity`, `radial_velocity_error`, `rv_chisq_pvalue`,
   `rv_renormalised_gof`, `rv_nb_transits` for 3220388198192519424. Needs the Gaia archive.
3. LAMOST MRS per-exposure RVs and a log g-free/fixed refit of its Mg b/Hα arms. The data are already
   in the EchoLens Nov-20 package and need an environment that can open the 21 MB archive.
4. MAST Sector 110 SPOC LC/TPF/DV release check and retrieval (portal).
5. LCO 2026-11-12 frames or reduction; high-resolution imaging. Both require external contact, which
   is not authorized under this commission.

## Integrity notes

No canonical document, TV01-B rule or original observation was modified. TRES numbers are labeled
HANDSHAKE_REPORTED throughout. Predictions are labeled THEORETICAL. No discovery, atmospheric, or
technosignature claim is made.
