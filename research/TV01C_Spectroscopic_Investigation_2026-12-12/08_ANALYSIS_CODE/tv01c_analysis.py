#!/usr/bin/env python3
"""TV01-C — TIC 4206066 stellar-parameter, radial-velocity and ephemeris analysis.

Reproducible, offline after the single input FITS has been downloaded.

Inputs
------
* Official MAST/SPOC Sector 32 light-curve FITS for TIC 4206066 (header used only
  for the TIC v8.1 stellar parameters it carries). Path is argument --s32-lc.
* Literal values transcribed in INPUTS below. Each carries a provenance tag:
    PRIMARY_VERIFIED   read by this script from an official archive file
    ECHOLENS_REPORTED  taken from an earlier EchoLens report (not re-queried here)
    HANDSHAKE_REPORTED transcribed from the TV01-C commission; NOT independently
                       verified (ExoFOP unreachable from this environment)
    PREPRINT_REPORTED  Rabtsevich preprint values as quoted in EchoLens reports

Outputs (written to --out, the TV01C research directory)
-------
05_STELLAR_PARAMETERS/stellar_parameter_inventory.csv
05_STELLAR_PARAMETERS/logg_discrepancy_tests.json
05_STELLAR_PARAMETERS/radius_scenarios.csv
06_RADIAL_VELOCITY/rv_ledger.csv
06_RADIAL_VELOCITY/rv_semi_amplitude_predictions.csv
06_RADIAL_VELOCITY/ephemeris_phases.json
07_STELLAR_COMPANIONS/rotation_synchronization_test.json
10_NIGHTSIDE_REASSESSMENT/irradiation_reassessment.json
09_FIGURES/*.png
13_AGENT_HANDOFF/claude_coordination_package.json

No value here is a new spectroscopic measurement. The TRES numbers are the
observer's reported summary; no TRES spectrum was available to analyze.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import pathlib
import sys

import numpy as np

# ---------------------------------------------------------------- constants (SI)
GM_SUN = 1.32712440018e20          # IAU 2015 nominal
R_SUN = 6.957e8                    # IAU 2015 nominal
R_EARTH = 6.3781e6                 # IAU 2015 nominal equatorial
GM_EARTH = 3.986004e14
GM_JUP = 1.26686534e17
T_SUN = 5772.0                     # IAU 2015 nominal
AU = 1.495978707e11
DAY = 86400.0
LOGG_SUN = math.log10(GM_SUN / R_SUN**2 * 100.0)   # cgs, ~4.438
H, C, KB = 6.62607015e-34, 2.99792458e8, 1.380649e-23

# ---------------------------------------------------------------- literal inputs
INPUTS = {
    "tres_2026_12_07": {
        "provenance": "HANDSHAKE_REPORTED",
        "note": "TV01-C commission text; ExoFOP record not reachable from this environment",
        "observer": "David Latham", "instrument": "TRES", "data_tag": 1573,
        "date_utc": "2026-12-07", "teff": 4250.0, "teff_err": 125.0,
        "logg": 3.50, "logg_err": 0.25, "mh": 0.00, "mh_err": 0.25,
        "vsini": 2.0, "vsini_err": 2.0, "rv_kms": 11.556, "rv_err_kms": None,
        "snr": 32.9, "classification": "Late K dwarf",
        "followup_request": "additional observation near orbital phase 0.75",
    },
    "preprint": {
        "provenance": "PREPRINT_REPORTED",
        "radius": 0.623, "radius_err": 0.019, "mass": 0.606, "mass_err": 0.015,
        "A": {"P": 3.182785, "P_err": 0.000006, "T0_bjd": 2460998.736, "T0_err": 0.003,
              "dur_h": 1.87, "dur_err_h": 0.05, "depth_ppm": 500.0},
        "B": {"P": 11.13274, "P_err": 0.00003, "T0_bjd": 2461000.865, "T0_err": 0.003,
              "dur_h": 1.6581, "dur_err_h": None, "depth_ppm": 1000.0},
    },
    "echolens": {
        "provenance": "ECHOLENS_REPORTED",
        "source": "EchoLens_TIC4206066_Scientific_Report.md (2026-11-20) and "
                  "EchoLens_Nightside_Research_Report.md (2026-11-20)",
        "parallax_mas": 28.0750, "parallax_err_mas": 0.0176,
        "tic_mass": 0.630, "tic_mass_err": 0.081, "tic_teff_err": 121.0,
        "tic_logg_err": 0.114, "tic_radius_err": 0.065,
        "ruwe": 1.2143, "astrometric_excess_noise_mas": 0.0935,
        "gaia_id": "3220388198192519424", "simbad_sptype": "K6 (quality D)",
        "lamost_lrs_class": "dM1 (low S/N)",
        "depth_A_ppm": 416.0, "depth_A_err": 35.0,
        "depth_B_ppm": 1016.0, "depth_B_err": 190.0,
        "neighbor_sep_arcsec": 11.08, "neighbor_tmag": 18.1293,
    },
}

FLWO = {"lat": 31.681, "lon": -110.878, "height_m": 2345.0}  # Fred Lawrence Whipple Obs.


def sha256(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_tic_header(path: pathlib.Path) -> dict:
    from astropy.io import fits
    hdr = fits.getheader(path, 0)
    keys = ["OBJECT", "TICID", "SECTOR", "CAMERA", "CCD", "TICVER", "RA_OBJ", "DEC_OBJ",
            "PMRA", "PMDEC", "TESSMAG", "TEFF", "LOGG", "MH", "RADIUS", "PROCVER", "DATE"]
    out = {k: hdr.get(k) for k in keys}
    out["provenance"] = "PRIMARY_VERIFIED"
    out["file"] = path.name
    out["sha256"] = sha256(path)
    out["md5"] = hashlib.md5(path.read_bytes()).hexdigest()
    return out


# ---------------------------------------------------------------- physics helpers
def logg_from(m_sun, r_sun):
    return math.log10(GM_SUN * m_sun / (r_sun * R_SUN) ** 2 * 100.0)


def radius_from_logg(m_sun, logg):
    return math.sqrt(GM_SUN * m_sun / (10 ** logg / 100.0)) / R_SUN


def lum(r_sun, teff):
    return r_sun**2 * (teff / T_SUN) ** 4


def planck_band(teff, lo_nm=600.0, hi_nm=1000.0, n=2000):
    lam = np.linspace(lo_nm, hi_nm, n) * 1e-9
    b = 2 * H * C**2 / lam**5 / np.expm1(H * C / (lam * KB * teff))
    # photon-weighted, flat response across the nominal TESS band (approximation)
    return np.trapezoid(b * lam / (H * C), lam)


def semi_major_axis_au(p_days, m_star):
    return ((GM_SUN * m_star) * (p_days * DAY) ** 2 / (4 * math.pi**2)) ** (1 / 3) / AU


def k_semi_amplitude(p_days, m_star_sun, m_comp_kg_gm, sini=1.0, e=0.0):
    """Exact two-body K (m/s). m_comp given as GM (m^3/s^2)."""
    gm_tot = GM_SUN * m_star_sun + m_comp_kg_gm
    return ((2 * math.pi / (p_days * DAY)) ** (1 / 3) * m_comp_kg_gm * sini
            / gm_tot ** (2 / 3) / math.sqrt(1 - e**2))


def max_duration_h(p_days, m_star, r_star, k=0.0, b=0.0):
    a_rs = semi_major_axis_au(p_days, m_star) * AU / (r_star * R_SUN)
    arg = math.sqrt((1 + k) ** 2 - b**2) / a_rs
    return p_days * 24 / math.pi * math.asin(min(arg, 1.0)), a_rs


def b_required(p_days, m_star, r_star, dur_h, k):
    a_rs = semi_major_axis_au(p_days, m_star) * AU / (r_star * R_SUN)
    s = math.sin(math.pi * dur_h / (p_days * 24)) * a_rs
    val = (1 + k) ** 2 - s**2
    return math.sqrt(val) if val > 0 else 0.0


# ---------------------------------------------------------------- analyses
def stellar_inventory(tic):
    t, p, e = INPUTS["tres_2026_12_07"], INPUTS["preprint"], INPUTS["echolens"]
    rows = [
        ("Teff [K]", tic["TEFF"], e["tic_teff_err"], "TIC v8.1 via SPOC S32 FITS header", "PRIMARY_VERIFIED (error ECHOLENS_REPORTED)"),
        ("Teff [K]", t["teff"], t["teff_err"], "TRES SPC 2026-12-07", t["provenance"]),
        ("Teff [K]", "~4000", None, "LAMOST MRS (2018) summary", "ECHOLENS_REPORTED"),
        ("log g [cgs]", tic["LOGG"], e["tic_logg_err"], "TIC v8.1 via SPOC S32 FITS header", "PRIMARY_VERIFIED (error ECHOLENS_REPORTED)"),
        ("log g [cgs]", t["logg"], t["logg_err"], "TRES SPC 2026-12-07", t["provenance"]),
        ("log g [cgs]", round(logg_from(p["mass"], p["radius"]), 3), None, "derived from preprint M,R", "DERIVED"),
        ("[M/H] [dex]", tic["MH"], None, "TIC v8.1 (null in header)", "PRIMARY_VERIFIED"),
        ("[M/H] [dex]", t["mh"], t["mh_err"], "TRES SPC 2026-12-07", t["provenance"]),
        ("Radius [Rsun]", tic["RADIUS"], e["tic_radius_err"], "TIC v8.1 via SPOC S32 FITS header", "PRIMARY_VERIFIED (error ECHOLENS_REPORTED)"),
        ("Radius [Rsun]", p["radius"], p["radius_err"], "Rabtsevich preprint (empirical)", p["provenance"]),
        ("Mass [Msun]", e["tic_mass"], e["tic_mass_err"], "TIC v8.1", e["provenance"]),
        ("Mass [Msun]", p["mass"], p["mass_err"], "Rabtsevich preprint (empirical)", p["provenance"]),
        ("Luminosity [Lsun]", round(lum(tic["RADIUS"], tic["TEFF"]), 4), None, "derived R^2 (T/Tsun)^4 from TIC", "DERIVED"),
        ("Parallax [mas]", e["parallax_mas"], e["parallax_err_mas"], "Gaia DR3", e["provenance"]),
        ("Distance [pc]", round(1000 / e["parallax_mas"], 3), None, "1/parallax (fractional error 0.06%)", "DERIVED"),
        ("Tmag", tic["TESSMAG"], None, "TIC v8.1 via SPOC S32 FITS header", "PRIMARY_VERIFIED"),
        ("vsini [km/s]", t["vsini"], t["vsini_err"], "TRES SPC 2026-12-07", t["provenance"]),
        ("RV [km/s]", t["rv_kms"], t["rv_err_kms"], "TRES 2026-12-07 (uncertainty not reported)", t["provenance"]),
        ("RUWE", e["ruwe"], None, "Gaia DR3", e["provenance"]),
        ("Spectral type", "K6", None, "SIMBAD (quality D)", e["provenance"]),
        ("Spectral type", "dM1", None, "LAMOST LRS 2014 automatic, low S/N", e["provenance"]),
        ("Spectral type", "Late K dwarf", None, "TRES 2026-12-07 preliminary", t["provenance"]),
    ]
    return [dict(parameter=a, value=b, uncertainty=c, source=d, provenance=f) for a, b, c, d, f in rows]


def logg_tests(tic):
    t, e, p = INPUTS["tres_2026_12_07"], INPUTS["echolens"], INPUTS["preprint"]
    out = {}
    # 1. direct statistical tension
    out["tension_vs_TIC_sigma"] = (tic["LOGG"] - t["logg"]) / math.hypot(e["tic_logg_err"], t["logg_err"])
    out["tension_vs_preprint_sigma"] = (logg_from(p["mass"], p["radius"]) - t["logg"]) / t["logg_err"]

    # 2. parallax/luminosity test: radius required by logg=3.5 at a mass grid,
    #    and the resulting brightness excess relative to the observed star at the
    #    fixed Gaia distance. Observed bolometric luminosity is represented by TIC
    #    (TIC v8 dwarf radii are themselves Gaia-distance based, independent of
    #    spectroscopic log g).
    l_obs = lum(tic["RADIUS"], tic["TEFF"])
    l_obs_err = l_obs * math.hypot(2 * e["tic_radius_err"] / tic["RADIUS"], 4 * e["tic_teff_err"] / tic["TEFF"])
    grid = []
    for m in (0.5, 0.606, 0.63, 0.8, 1.0, 1.2, 1.5):
        for lg in (t["logg"] - t["logg_err"], t["logg"], t["logg"] + t["logg_err"]):
            r = radius_from_logg(m, lg)
            l = lum(r, t["teff"])
            band_ratio = (r / tic["RADIUS"]) ** 2 * planck_band(t["teff"]) / planck_band(tic["TEFF"])
            grid.append({"mass": m, "logg": round(lg, 2), "radius_rsun": round(r, 3),
                         "lum_lsun": round(l, 4), "lum_ratio_to_observed": round(l / l_obs, 2),
                         "bolometric_dmag_brighter": round(2.5 * math.log10(l / l_obs), 2),
                         "tess_band_dmag_brighter_blackbody": round(2.5 * math.log10(band_ratio), 2)})
    out["observed_luminosity_lsun"] = l_obs
    out["observed_luminosity_err_lsun"] = l_obs_err
    out["logg_radius_luminosity_grid"] = grid

    # radius the star must have at TRES Teff to match the observed luminosity
    r_at_tres_teff = math.sqrt(l_obs) / (t["teff"] / T_SUN) ** 2
    out["radius_at_TRES_teff_fixed_luminosity_rsun"] = r_at_tres_teff
    out["logg_implied_at_TRES_teff_fixed_luminosity"] = {
        str(m): logg_from(m, r_at_tres_teff) for m in (0.55, 0.606, 0.63, 0.7)}
    # Parallax precision is not the limiting factor: 0.06 % in distance = 0.0014 mag.
    out["parallax_distance_modulus_err_mag"] = 5 / math.log(10) * e["parallax_err_mas"] / e["parallax_mas"]

    # 3. main-sequence lifetime scaling (order of magnitude): t_MS ~ 10 Gyr (M/Msun)^-2.5
    out["ms_lifetime_gyr_scaling"] = {str(m): 10 * m ** -2.5 for m in (0.606, 0.63)}

    # 4. transit-duration / stellar-density consistency for both candidates
    dens = []
    for label, sig, depth in (("A", p["A"], e["depth_A_ppm"]), ("B", p["B"], e["depth_B_ppm"])):
        for scen, m, r in (("dwarf_TIC", e["tic_mass"], tic["RADIUS"]),
                           ("dwarf_preprint", p["mass"], p["radius"]),
                           ("logg3.5_M0.63", 0.63, radius_from_logg(0.63, 3.5)),
                           ("logg3.5_M1.0", 1.0, radius_from_logg(1.0, 3.5))):
            k = math.sqrt(depth * 1e-6)
            tmax, a_rs = max_duration_h(sig["P"], m, r, k=k, b=0.0)
            breq = b_required(sig["P"], m, r, sig["dur_h"], k)
            dens.append({"signal": label, "scenario": scen, "mass": m, "radius": round(r, 3),
                         "rho_solar": round(m / r**3, 4), "a_over_rstar": round(a_rs, 2),
                         "T14_max_b0_h": round(tmax, 3), "observed_T14_h": sig["dur_h"],
                         "impact_parameter_required": round(breq, 3),
                         "geometric_fraction_with_b_ge_required": round(max(0.0, (1 + k - breq) / (1 + k)), 4)})
    out["transit_duration_density"] = dens
    return out


def radius_scenarios(tic):
    e, p = INPUTS["echolens"], INPUTS["preprint"]
    t = INPUTS["tres_2026_12_07"]
    l_obs = lum(tic["RADIUS"], tic["TEFF"])
    scen = [
        ("TIC v8.1", tic["RADIUS"], e["tic_mass"]),
        ("Preprint empirical", p["radius"], p["mass"]),
        ("TRES Teff at fixed observed L", math.sqrt(l_obs) / (t["teff"] / T_SUN) ** 2, e["tic_mass"]),
        ("TRES logg 3.5, M=0.63 (hypothetical)", radius_from_logg(0.63, 3.5), 0.63),
        ("TRES logg 3.5, M=1.0 (hypothetical)", radius_from_logg(1.0, 3.5), 1.0),
    ]
    rows = []
    for name, r, m in scen:
        for sig, d, de in (("A", e["depth_A_ppm"], e["depth_A_err"]), ("B", e["depth_B_ppm"], e["depth_B_err"])):
            rp = math.sqrt(d * 1e-6) * r * R_SUN / R_EARTH
            rp_err = rp * 0.5 * de / d
            per = INPUTS["preprint"][sig]["P"]
            a = semi_major_axis_au(per, m)
            rows.append({"scenario": name, "r_star": round(r, 3), "m_star": m, "signal": sig,
                         "depth_ppm": d, "rp_earth_undiluted": round(rp, 2),
                         "rp_err_from_depth_only": round(rp_err, 2), "a_au": round(a, 5),
                         "note": "lower limit if diluted by other light; conditional on host = TIC 4206066"})
    return rows


def rv_predictions():
    e, p = INPUTS["echolens"], INPUTS["preprint"]
    m_star = e["tic_mass"]
    comps = [("1 Earth mass", GM_EARTH), ("5 Earth masses", 5 * GM_EARTH),
             ("10 Earth masses", 10 * GM_EARTH), ("Neptune (17.15 ME)", 17.15 * GM_EARTH),
             ("Saturn (0.299 MJ)", 0.299 * GM_JUP), ("Jupiter", GM_JUP),
             ("13 MJ", 13 * GM_JUP), ("0.08 Msun", 0.08 * GM_SUN),
             ("0.2 Msun", 0.2 * GM_SUN), ("0.5 Msun", 0.5 * GM_SUN)]
    rows = []
    for sig in ("A", "B"):
        per = p[sig]["P"]
        for name, gm in comps:
            k = k_semi_amplitude(per, m_star, gm)
            rows.append({"signal": sig, "period_d": per, "m_star_msun": m_star, "companion": name,
                         "K_m_s_sini1_circular": round(k, 3),
                         "peak_to_peak_km_s": round(2 * k / 1000, 4),
                         "kind": "THEORETICAL PREDICTION"})
    return rows


def ephemeris_phases():
    from astropy import units as u
    from astropy.coordinates import AltAz, EarthLocation, SkyCoord, get_sun
    from astropy.time import Time
    from astropy.utils import iers
    iers.conf.auto_download = False
    iers.conf.auto_max_age = None

    p = INPUTS["preprint"]
    loc = EarthLocation(lat=FLWO["lat"] * u.deg, lon=FLWO["lon"] * u.deg, height=FLWO["height_m"] * u.m)
    tgt = SkyCoord(80.859826656 * u.deg, -1.326964010 * u.deg, frame="icrs")

    def phase(bjd, sig):
        n = (bjd - p[sig]["T0_bjd"]) / p[sig]["P"]
        epoch = math.floor(n)
        ph = n - epoch
        sig_t = math.hypot(p[sig]["T0_err"], abs(round(n)) * p[sig]["P_err"])
        return ph, epoch, sig_t / p[sig]["P"]

    def bjd_of(t):
        ltt = t.light_travel_time(tgt, kind="barycentric", location=loc)
        return (t.tdb + ltt).jd

    def night_samples(date_iso, step_min=10):
        t0 = Time(date_iso + "T00:00:00", scale="utc")
        ts = t0 + np.arange(0, 24 * 60, step_min) * u.min
        frame = AltAz(obstime=ts, location=loc)
        alt_t = tgt.transform_to(frame).alt.deg
        alt_s = get_sun(ts).transform_to(frame).alt.deg
        ok = (alt_t > 30) & (alt_s < -12)
        return ts[ok], alt_t[ok]

    res = {"site": "FLWO (TRES), lat/lon/height " + str(FLWO),
           "convention": "phase 0 = predicted transit midpoint; for a circular orbit the star's RV "
                         "is -K sin(2*pi*phase): phase 0.25 = minimum (blueshift), 0.75 = maximum",
           "ephemerides": {k: {kk: p[k][kk] for kk in ("P", "P_err", "T0_bjd", "T0_err")} for k in ("A", "B")}}

    ts, _ = night_samples("2026-12-07")
    if len(ts):
        b0, b1 = bjd_of(ts[0]), bjd_of(ts[-1])
        res["dec07_observable_window_utc"] = [ts[0].iso, ts[-1].iso]
        res["dec07_phase_range"] = {}
        for sig in ("A", "B"):
            p0, e0, s0 = phase(b0, sig)
            p1, e1, _ = phase(b1, sig)
            res["dec07_phase_range"][sig] = {"phase_start": round(p0, 4), "phase_end": round(p1, 4),
                                             "epoch_start": e0, "phase_1sigma_ephemeris": round(s0, 5)}
    # Also the date-agnostic span 2026-12-07 00:00-24:00 UTC
    res["dec07_full_utc_day_phase"] = {}
    for sig in ("A", "B"):
        t_a, t_b = Time("2026-12-07T00:00:00", scale="utc"), Time("2026-12-08T00:00:00", scale="utc")
        res["dec07_full_utc_day_phase"][sig] = [round(phase(bjd_of(t_a), sig)[0], 4), round(phase(bjd_of(t_b), sig)[0], 4)]

    # Upcoming phase-0.75 (and 0.25) instants observable from FLWO, Dec 12 2026 – Feb 28 2027
    upcoming = {}
    start = Time("2026-12-12T00:00:00", scale="utc")
    stop = Time("2027-02-28T00:00:00", scale="utc")
    for sig in ("A", "B"):
        per, t0 = p[sig]["P"], p[sig]["T0_bjd"]
        lst = []
        n = math.ceil((bjd_of(start) - t0) / per - 0.75)
        while True:
            for target_phase in (0.25, 0.75):
                bjd = t0 + (n + target_phase) * per
                # approximate UTC: remove ~69 s TDB-UTC and barycentric term (<=8.3 min) via iteration
                t = Time(bjd, format="jd", scale="tdb").utc
                for _ in range(2):
                    t = t - (bjd_of(t) - bjd) * u.day
                if t > stop:
                    break
                if t < start:
                    continue
                frame = AltAz(obstime=t, location=loc)
                alt_t = float(tgt.transform_to(frame).alt.deg)
                alt_s = float(get_sun(t).transform_to(frame).alt.deg)
                lst.append({"phase": target_phase, "utc": t.iso[:16], "bjd_tdb": round(bjd, 4),
                            "target_alt_deg_flwo": round(alt_t, 1), "sun_alt_deg": round(alt_s, 1),
                            "observable_flwo": bool(alt_t > 30 and alt_s < -12)})
            if t > stop:
                break
            n += 1
        upcoming[sig] = lst
    res["upcoming_quadratures"] = upcoming
    return res


def rotation_sync(tic):
    t = INPUTS["tres_2026_12_07"]
    out = {"assumption": "tidally synchronized, aligned rotation (i ~ 90 deg for an eclipsing/transiting "
                         "configuration); vsini from TRES is HANDSHAKE_REPORTED and unverified",
           "tres_vsini": t["vsini"], "tres_vsini_err": t["vsini_err"], "cases": []}
    for sig in ("A", "B"):
        per = INPUTS["preprint"][sig]["P"]
        for name, r in (("TIC", tic["RADIUS"]), ("preprint", INPUTS["preprint"]["radius"])):
            v = 2 * math.pi * r * R_SUN / (per * DAY) / 1000
            out["cases"].append({"signal": sig, "radius_source": name, "v_eq_sync_km_s": round(v, 2),
                                 "deficit_sigma_vs_tres": round((v - t["vsini"]) / t["vsini_err"], 2)})
    out["caveat"] = ("TRES resolving power (~44,000) gives an instrumental width of ~6.8 km/s FWHM; "
                     "vsini values below ~3-4 km/s are generally upper-limit-like. A ~10 km/s synchronized "
                     "rotator would however be measurably broadened. Synchronization applies only if the "
                     "3.18-d signal were a stellar-mass companion orbiting THIS star.")
    return out


def irradiation(tic):
    e, p, t = INPUTS["echolens"], INPUTS["preprint"], INPUTS["tres_2026_12_07"]
    l_tic = lum(tic["RADIUS"], tic["TEFF"])
    out = {"principle": "At fixed Gaia distance and measured bolometric flux the luminosity is set by "
                        "photometry, not by spectroscopic Teff. A Teff revision at fixed L changes the inferred "
                        "radius (R ∝ Teff^-2) but not irradiation or equilibrium temperature.", "rows": []}
    for name, l, m in (("TIC luminosity", l_tic, e["tic_mass"]),
                       ("TRES Teff with TIC radius (inconsistent with fixed flux; upper bracket)", lum(tic["RADIUS"], t["teff"]), e["tic_mass"])):
        for sig in ("A", "B"):
            a = semi_major_axis_au(p[sig]["P"], m)
            s = l / a**2
            # zero albedo, full redistribution: Teq = Tsun * sqrt(Rsun / 2 AU) * L^1/4 / sqrt(a) = 278.6 K ...
            teq = T_SUN * math.sqrt(R_SUN / (2 * AU)) * l ** 0.25 / math.sqrt(a)
            out["rows"].append({"case": name, "signal": sig, "L_lsun": round(l, 4), "a_au": round(a, 5),
                                "S_earth_units": round(s, 1), "Teq_K_A0_full_redistribution": round(teq, 0)})
    out["nightside_threshold_dependence"] = (
        "The Nov-20 nightside thresholds were expressed relative to the measured TESS count rate and the "
        "observed Gaia XP spectrum at 35.62 pc; they do not depend on Teff or log g. A revised stellar radius "
        "changes only conditional planet radii/projected geometry. No recalculation is warranted.")
    return out


def figures(tic, lg, rv_rows, outdir: pathlib.Path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    e, t = INPUTS["echolens"], INPUTS["tres_2026_12_07"]

    # Fig 1 — Teff–log g with the fixed-luminosity locus
    fig, ax = plt.subplots(figsize=(6.4, 4.8), dpi=150)
    teffs = np.linspace(3700, 4700, 200)
    l_obs = lg["observed_luminosity_lsun"]
    for m, ls in ((0.55, ":"), (0.63, "-"), (0.75, "--")):
        r = np.sqrt(l_obs) / (teffs / T_SUN) ** 2
        g = np.log10(GM_SUN * m / (r * R_SUN) ** 2 * 100)
        ax.plot(teffs, g, ls, color="0.35", lw=1.2, label=f"Gaia-distance luminosity locus, M={m}")
    for rr in (1.0, 2.0, 3.0):
        g = np.full_like(teffs, logg_from(0.63, rr))
        ax.plot(teffs, g, color="0.8", lw=0.8)
        ax.text(4690, g[0] - 0.03, f"R={rr:.0f} R☉ (M=0.63)", fontsize=7, ha="left", color="0.5")
    ax.errorbar(tic["TEFF"], tic["LOGG"], xerr=e["tic_teff_err"], yerr=e["tic_logg_err"], fmt="o",
                color="#1f77b4", capsize=3, label="TIC v8.1 (FITS header)")
    ax.errorbar(t["teff"], t["logg"], xerr=t["teff_err"], yerr=t["logg_err"], fmt="s",
                color="#d62728", capsize=3, label="TRES Dec 7 (reported, unverified)")
    pr = INPUTS["preprint"]
    ax.plot(4020, logg_from(pr["mass"], pr["radius"]), "^", color="#2ca02c", label="Preprint M,R (Teff≈4020)")
    ax.set_xlim(4700, 3700); ax.set_ylim(5.1, 2.9)
    ax.set_xlabel("Effective temperature [K]"); ax.set_ylabel("log g [cgs]")
    ax.set_title("TIC 4206066: reported TRES log g vs distance-constrained locus", fontsize=9)
    ax.legend(fontsize=7, loc="lower left"); fig.tight_layout()
    fig.savefig(outdir / "fig1_teff_logg_locus.png"); plt.close(fig)

    # Fig 2 — RV semi-amplitude vs companion mass
    fig, ax = plt.subplots(figsize=(6.4, 4.4), dpi=150)
    masses_gm = np.logspace(math.log10(GM_EARTH), math.log10(0.5 * GM_SUN), 300)
    for sig, col in (("A", "#ff7f0e"), ("B", "#9467bd")):
        per = INPUTS["preprint"][sig]["P"]
        k = [k_semi_amplitude(per, e["tic_mass"], mm) for mm in masses_gm]
        ax.loglog(masses_gm / GM_EARTH, k, color=col, label=f"Signal {sig}, P={per} d")
    for y, lab in ((50, "~TRES recon single-visit scale (assumed, tens of m/s)"), (1000, "1 km/s")):
        ax.axhline(y, color="0.6", ls="--", lw=0.8); ax.text(1.2, y * 1.15, lab, fontsize=7, color="0.4")
    for mm, lab in ((317.8, "1 MJ"), (13 * 317.8, "13 MJ"), (0.08 * 332946, "0.08 M☉")):
        ax.axvline(mm, color="0.85", lw=0.8); ax.text(mm * 1.05, 0.12, lab, fontsize=7, rotation=90, color="0.4")
    ax.set_xlabel("Companion mass × sin i [Earth masses]"); ax.set_ylabel("Predicted K [m/s] (circular)")
    ax.set_title("THEORETICAL RV semi-amplitudes for M★ = 0.63 M☉", fontsize=9)
    ax.legend(fontsize=7); fig.tight_layout(); fig.savefig(outdir / "fig2_rv_semi_amplitude.png"); plt.close(fig)


def write_csv(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--s32-lc", required=True, type=pathlib.Path)
    ap.add_argument("--out", required=True, type=pathlib.Path)
    a = ap.parse_args(argv)
    out = a.out
    tic = read_tic_header(a.s32_lc)

    inv = stellar_inventory(tic)
    write_csv(out / "05_STELLAR_PARAMETERS/stellar_parameter_inventory.csv", inv)
    lg = logg_tests(tic)
    (out / "05_STELLAR_PARAMETERS/logg_discrepancy_tests.json").write_text(json.dumps(lg, indent=2))
    rs = radius_scenarios(tic)
    write_csv(out / "05_STELLAR_PARAMETERS/radius_scenarios.csv", rs)
    rv = rv_predictions()
    write_csv(out / "06_RADIAL_VELOCITY/rv_semi_amplitude_predictions.csv", rv)
    t = INPUTS["tres_2026_12_07"]
    write_csv(out / "06_RADIAL_VELOCITY/rv_ledger.csv", [
        {"date_utc": t["date_utc"], "time_utc": "NOT AVAILABLE", "bjd_tdb": "NOT AVAILABLE",
         "instrument": "TRES (FLWO 1.5 m)", "rv_km_s": t["rv_kms"], "rv_err_km_s": "NOT REPORTED",
         "frame": "barycentric, TRES absolute zero-point (assumed; unverified)",
         "zero_point_note": "TRES recon RVs are on an absolute scale; offsets of order 0.1 km/s vs Gaia/LAMOST must be allowed",
         "quality": f"SNR {t['snr']} (reported)", "source_id": f"ExoFOP spectroscopy tag {t['data_tag']} (reported)",
         "provenance": t["provenance"]},
        {"date_utc": "2018-01-29", "time_utc": "12:33:39-13:40:29 (3 exposures)", "bjd_tdb": "see Nov-20 package",
         "instrument": "LAMOST MRS", "rv_km_s": "NOT RETRIEVED HERE", "rv_err_km_s": "",
         "frame": "LAMOST MRS pipeline (barycentric)", "zero_point_note": "LAMOST MRS has a known few-km/s-level zero-point offset to be calibrated",
         "quality": "coadd S/N 46 blue / 153 red (reported)", "source_id": "LAMOST DR MRS FITS in EchoLens Nov-20 package",
         "provenance": "ECHOLENS_REPORTED (velocity values inside an archive not reachable through the Drive connector size limit)"},
        {"date_utc": "2014-11-04", "time_utc": "18:46:59-19:23:37", "bjd_tdb": "see Nov-20 package",
         "instrument": "LAMOST LRS", "rv_km_s": "NOT RETRIEVED HERE", "rv_err_km_s": "",
         "frame": "LAMOST LRS pipeline", "zero_point_note": "low resolution; RV precision ~5 km/s, not useful for planets",
         "quality": "S/N 1.2 (g) – 15 (i) (reported)", "source_id": "LAMOST LRS FITS in EchoLens Nov-20 package",
         "provenance": "ECHOLENS_REPORTED"},
        {"date_utc": "2014-07..2017-05 (mean)", "time_utc": "", "bjd_tdb": "", "instrument": "Gaia DR3 RVS",
         "rv_km_s": "NOT RETRIEVED HERE", "rv_err_km_s": "", "frame": "Gaia DR3 barycentric",
         "zero_point_note": "a mean value; rv_chisq_pvalue / rv_renormalised_gof would indicate variability",
         "quality": "", "source_id": "gaia_dr3.gaia_source 3220388198192519424",
         "provenance": "DEPENDENCY — Gaia archive unreachable from this environment"},
    ])
    ph = ephemeris_phases()
    (out / "06_RADIAL_VELOCITY/ephemeris_phases.json").write_text(json.dumps(ph, indent=2))
    rot = rotation_sync(tic)
    (out / "07_STELLAR_COMPANIONS/rotation_synchronization_test.json").write_text(json.dumps(rot, indent=2))
    irr = irradiation(tic)
    (out / "10_NIGHTSIDE_REASSESSMENT/irradiation_reassessment.json").write_text(json.dumps(irr, indent=2))
    figures(tic, lg, rv, out / "09_FIGURES")

    pkg = {"package": "TV01-C -> Claude (TV01-B / Sector 110 photometry) coordination package",
           "generated_utc": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(),
           "tic_header_verified": tic,
           "recommended_stellar_model": {
               "adopt": "TIC v8.1 dwarf solution (R=0.648±0.065, M=0.630±0.081, Teff 4010±121, logg 4.614±0.114)",
               "alternative_radius_bracket_rsun": [round(INPUTS["preprint"]["radius"], 3),
                                                   round(lg["radius_at_TRES_teff_fixed_luminosity_rsun"], 3),
                                                   tic["RADIUS"]],
               "reject_for_transit_modeling": "TRES logg 3.5 (R≈2.3–2.9 Rsun) — inconsistent with Gaia-distance luminosity by ~3 mag",
           },
           "logg_tension_sigma": lg["tension_vs_TIC_sigma"],
           "rv": {"measured": "single TRES value 11.556 km/s (reported, no uncertainty) — no orbital constraint",
                  "theory_K_table": "06_RADIAL_VELOCITY/rv_semi_amplitude_predictions.csv"},
           "multiplicity": {"spectroscopic": "no evidence available (no CCF inspected); TRES reported single-star SPC fit",
                            "rotation": rot["cases"]},
           "requests_to_claude": ["Sector 110 orbit-2 FFI B33 (2026-11-23 ~17:47 UTC) depth/duration if obtained",
                                  "first SPOC 2-min PDCSAP/TPF/DV for S110 when public (none on MAST S3 as of 2026-12-12)",
                                  "PRF-based centroid / source localization and revised contamination ratio",
                                  "fitted T14 and ingress shape for A and B (constrains stellar density)"],
           "outputs": sorted(str(p.relative_to(out)) for p in out.rglob("*") if p.is_file())}
    (out / "13_AGENT_HANDOFF/claude_coordination_package.json").write_text(json.dumps(pkg, indent=2, default=str))
    print(json.dumps({"logg_tension_sigma": lg["tension_vs_TIC_sigma"],
                      "dec07": ph.get("dec07_phase_range"),
                      "r_at_tres_teff": lg["radius_at_TRES_teff_fixed_luminosity_rsun"]}, indent=2))


if __name__ == "__main__":
    sys.exit(main())
