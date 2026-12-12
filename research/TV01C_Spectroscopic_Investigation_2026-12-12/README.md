# TV01C_Spectroscopic_Investigation_2026-12-12

TV01-C spectroscopic investigation and stellar-host verification for TIC 4206066 (TOI 7930).
This package is complementary to TV01-B and does not amend it.

Start here: [`12_SCIENTIFIC_REPORT/TV01C_EXECUTIVE_REPORT.md`](12_SCIENTIFIC_REPORT/TV01C_EXECUTIVE_REPORT.md)

| Deliverable | Location |
|---|---|
| A. Spectroscopic observation registry | `02_OBSERVATION_RECORDS/spectroscopic_observation_registry.csv`, `01_SOURCE_REGISTRY/source_registry.json` |
| B. Stellar parameter comparison | `05_STELLAR_PARAMETERS/stellar_parameter_inventory.csv` |
| C. Spectral analysis report | `04_REDUCED_SPECTRA/SPECTRAL_ANALYSIS_STATUS.md` (no spectrum available; pending) |
| D. Radial-velocity ledger | `06_RADIAL_VELOCITY/` |
| E. Surface-gravity discrepancy report | `05_STELLAR_PARAMETERS/LOGG_DISCREPANCY_REPORT.md` |
| F. Stellar companion assessment | `07_STELLAR_COMPANIONS/` |
| G. Updated EchoLens calculations | `05_STELLAR_PARAMETERS/radius_scenarios.csv`, `10_NIGHTSIDE_REASSESSMENT/` |
| H. Coordination package | `13_AGENT_HANDOFF/` |
| I. Executive report | `12_SCIENTIFIC_REPORT/` |
| J. Reproducible package | this README, `08_ANALYSIS_CODE/` |

## Reproduce

```bash
python3 -m venv venv && ./venv/bin/pip install -r 08_ANALYSIS_CODE/requirements-tv01c.lock.txt
mkdir -p /tmp/tv01c_dl && curl -o /tmp/tv01c_dl/s32_lc.fits \
  https://stpubdata.s3.amazonaws.com/tess/public/tid/s0032/0000/0000/0420/6066/tess2020324010417-s0032-0000000004206066-0200-s_lc.fits
sha256sum /tmp/tv01c_dl/s32_lc.fits   # expect 764dad34b3bbd467eef973a1d09f640a97321824e6739ac6a0c69cf40c31b0e7
./venv/bin/python -I 08_ANALYSIS_CODE/tv01c_analysis.py --s32-lc /tmp/tv01c_dl/s32_lc.fits --out .
```

Software: Python 3.13, numpy 2.5.5, scipy 1.18.1, astropy 8.0.3, matplotlib 3.11.2 (full lock file
in `08_ANALYSIS_CODE/`). The script runs offline after the one download. Astropy IERS auto-download is
disabled; the Earth-orientation error this introduces is irrelevant at the minute/degree precision
used. The FITS file itself is not committed: it is an official MAST product, recoverable by URL and
checksum.

Provenance tags used in every table: `PRIMARY_VERIFIED`, `ECHOLENS_REPORTED`,
`HANDSHAKE_REPORTED` (unverified TRES summary), `PREPRINT_REPORTED`, `DERIVED`, `THEORETICAL PREDICTION`.
