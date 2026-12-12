# TV01-C · Deliverable D — Radial-velocity ledger and phase analysis

Files: `rv_ledger.csv`, `rv_semi_amplitude_predictions.csv`, `ephemeris_phases.json`, `../09_FIGURES/fig2_rv_semi_amplitude.png`.

## Measured velocities

| Date (UTC) | Instrument | RV [km/s] | σ | Status |
|---|---|---:|---|---|
| 2026-12-07 (time not available) | TRES | 11.556 | not reported | Reported in commission; ExoFOP unverified |
| 2018-01-29 (3 × 20 min) | LAMOST MRS | — | — | Exists in the EchoLens Nov-20 package; values not extracted here (archive too large for connector) |
| 2014-11-04 | LAMOST LRS | — | — | Low resolution; ~km/s precision; not useful for planets |
| 2014–2017 mean | Gaia DR3 RVS | — | — | Not retrieved (Gaia archive unreachable). **Highest-priority dependency** |

**A single velocity constrains no orbit.** No orbital solution is fitted, and none should be until at
least two phase-separated, same-instrument velocities with stated errors exist.

What a single value *can* be used for: a comparison with the Gaia DR3 mean RV and with LAMOST MRS.
A difference of several km/s (beyond the ~0.1–0.5 km/s inter-instrument zero-point allowance) would
point to a stellar-mass companion. Agreement would not exclude one, because epochs could coincide in
phase. Gaia's `rv_chisq_pvalue` and `rv_renormalised_gof` flags give an independent variability test.

## Which ephemeris defines "phase 0.75"? (inference)

Ephemerides (preprint, BJD_TDB): A P = 3.182785 ± 0.000006 d, T0 = 2460998.736 ± 0.003;
B P = 11.13274 ± 0.00003 d, T0 = 2461000.865 ± 0.003. Phase 0 = transit. For a circular orbit,
RV★ = −K sin 2πφ: φ = 0.25 is minimum, φ = 0.75 is maximum.

The target was observable from FLWO (altitude > 30°, Sun < −12°) on 2026-12-07 between 04:20 and
11:10 UTC. In that window:

| Ephemeris | Phase range on Dec 7 night | Epoch | 1σ ephemeris phase error |
|---|---|---:|---:|
| B (11.13 d, TOI 7930.01) | **0.207 – 0.233** | 34 | 0.0003 |
| A (3.18 d, TOI 7930.02) | 0.319 – 0.409 | 120 | 0.001 |

Whatever the exposure time that night, the first TRES spectrum sits **at quadrature (φ ≈ 0.22) of
the 11.13-d candidate**. A second spectrum "near phase 0.75" is the opposite quadrature, which
maximizes the velocity lever arm (2K). For A, Dec 7 is near φ ≈ 0.3–0.4, and requesting 0.75 has no
such special rationale. **The request is therefore most likely defined on the 11.13-day (B)
ephemeris.** This is an inference. TFOP may use the SPOC/QLP TOI ephemeris rather than the
preprint's, though the two should agree closely.

### Upcoming quadratures observable from FLWO (exact instant at altitude > 30°, night)

* **B φ = 0.75:** 2026-12-13 05:19 UTC · 2026-12-24 08:30 UTC. B φ = 0.25: 2027-01-21 04:30 UTC.
* A φ = 0.75: 2026-12-21 06:46 · 2027-01-06 04:43 · 2027-01-22 02:40 · 2027-01-25 07:04 · 2027-02-10 05:01 · 2027-02-26 02:59 UTC.

A tolerance of ±0.05 in phase (±13 h for B) widens these windows. The second TRES visit, if it was
made, most likely falls on the night of **Dec 12/13 UTC** or **Dec 23/24 UTC**.

## Predicted semi-amplitudes (THEORETICAL; M★ = 0.63 M☉, circular, sin i = 1)

| Companion | K (A, 3.18 d) | K (B, 11.13 d) |
|---|---:|---:|
| 5 M⊕ | 3.0 m/s | 1.9 m/s |
| Neptune (17 M⊕) | 10.1 m/s | 6.7 m/s |
| Saturn | 56 m/s | 37 m/s |
| Jupiter | 188 m/s | 124 m/s |
| 13 MJ | 2.4 km/s | 1.6 km/s |
| 0.08 M☉ | 14.5 km/s | 9.6 km/s |
| 0.2 M☉ | 32.8 km/s | 21.6 km/s |

Interpretation for a two-epoch TRES reconnaissance at opposite quadratures (assumed precision of
tens of m/s to ~0.1 km/s at S/N ≈ 33; not a stated value):

* An **unchanged velocity (|ΔRV| ≲ 0.2–0.3 km/s)** would exclude a stellar or brown-dwarf companion
  on the B period orbiting this star (expected 2K ≥ 3 km/s for ≥ 13 MJ). This is the main
  eclipsing-binary test that recon RVs serve.
* It would **not** test a planet. Planetary masses expected for ~2.2 R⊕ (likely ≲ 10–20 M⊕) give
  K ≲ 10 m/s, which needs a precision-RV instrument on many epochs (e.g. an M-dwarf-optimized
  spectrograph).
* A large ΔRV would indicate a massive companion, though not necessarily on the transit period. A
  consistent orbit requires more epochs.
* Stellar activity jitter for a slowly rotating (vsini ≈ 2 km/s) K/M dwarf is typically m/s-level,
  irrelevant at reconnaissance precision.
