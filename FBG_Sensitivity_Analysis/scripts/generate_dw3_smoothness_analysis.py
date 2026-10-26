#!/usr/bin/env python3
"""
DW-3 (ORMOCER-T, 200 um) smoothness / tracking analysis.

Same pipeline as POLY-2 (generate_poly2_sensor_grids.py + plot_poly2_only_no_cuts.py):
  - RTD spline (1 knot every 2.5 min) -> rms_spl = "non-smoothness" of the bath
  - FBG (mean of both polarizations, 1 s rolling window) converted to mK
  - Tracking RMS = RMS(T_FBG - T_RTD) after removing the plateau mean
  - Colour criterion (NOT a cut): good plateau if rms_spl <= 1.5 mK and PTP < 150 mK

Configuration taken from the DW-3 notebooks (notebooks/DW3_Ormocer):
  - RTD reference: RTD-6 (capsule)
  - TIME_SHIFT: Run1 = 1h-103s, Run2/Run3 = 2h-100s
  - Manual plateaus exactly as defined in the notebooks
  - Sensitivities: Run2/Run3 from notebook outputs; Run1 S1-S3 from the
    previous validated DW-3 script; Run1 S4 = mean(Run2, Run3) (not printed in notebook)
"""
import os
import datetime
import numpy as np
import pandas as pd
import uproot
from scipy.interpolate import splrep, splev
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

BASE = "/afs/cern.ch/user/v/vgarciap/rtd-calibration-ana/FBG_Sensitivity_Analysis"
OUTPUT_DIR = os.path.join(BASE, "figures")
BRAIN_DIR = "/afs/cern.ch/user/v/vgarciap/.gemini/antigravity-ide/brain/81cafc34-7bab-4d53-9c9d-8bd02d211614"
os.makedirs(OUTPUT_DIR, exist_ok=True)

SMOOTH_THR = 1.5   # mK, same criterion as PEEK-4 / POLY-2 (colour only, no cut)
PTP_THR = 150.0    # mK
N_SENSORS = 4
RTD_IDX = 6  # Corresponds to RTD-7 physically (7th sensor, 0-indexed)

CONFIG = [
    {
        'run_id': 'Run 1 (02/02/26)',
        'file': '/eos/user/j/jcapotor/FBGdata/ROOTFiles/pressure_setup/20260202.root',
        'date': (2026, 2, 2),
        'shift': 3600.0 - 103.0,
        'sens': [4.654, 4.673, 4.797, (4.79 + 4.69) / 2.0],
        'plateaus': [
            ('P1_R1', '16:57:00', '17:01:00'),
            ('P2_R1', '17:08:00', '17:12:00'),
            ('P3_R1', '17:17:00', '17:21:00'),
            ('P4_R1', '17:26:00', '17:30:00'),
            ('P5_R1', '17:46:00', '17:50:00'),
        ]
    },
    {
        'run_id': 'Run 2 (04/02/26)',
        'file': '/eos/user/j/jcapotor/FBGdata/ROOTFiles/pressure_setup/20260204.root',
        'date': (2026, 2, 4),
        'shift': 7200.0 - 100.0,
        'sens': [4.65, 4.70, 4.79, 4.79],
        'plateaus': [
            ('P1_R2', '15:15:00', '15:22:00'),
            ('P2_R2', '15:36:00', '15:43:00'),
            ('P3_R2', '15:53:00', '16:00:00'),
            ('P4_R2', '16:10:00', '16:17:00'),
            ('P5_R2', '16:28:00', '16:35:00'),
            ('P6_R2', '16:49:00', '16:56:00'),
            ('P7_R2', '17:08:00', '17:15:00'),
        ]
    },
    {
        'run_id': 'Run 3 (11/02/26)',
        'file': '/eos/user/j/jcapotor/FBGdata/ROOTFiles/pressure_setup/20260211.root',
        'date': (2026, 2, 11),
        'shift': 7200.0 - 100.0,
        'sens': [4.73, 4.64, 4.74, 4.69],
        'plateaus': [
            ('P1_R3', '15:59:00', '16:05:00'),
            ('P2_R3', '16:14:00', '16:20:00'),
            ('P3_R3', '16:28:00', '16:34:00'),
            ('P4_R3', '16:46:00', '16:52:00'),
            ('P5_R3', '17:01:00', '17:07:00'),
            ('P6_R3', '17:18:00', '17:24:00'),
            ('P7_R3', '17:35:00', '17:41:00'),
        ]
    },
]


def epoch(y, m, d, hms):
    h, mi, s = map(int, hms.split(':'))
    return (datetime.datetime(y, m, d, h, mi, s) - datetime.datetime(1970, 1, 1)).total_seconds()


def tracking_rms(tT, T_mK, t_fbg, fbg_mK, t0, tf, lag, n_win):
    if not np.isfinite(lag):
        return np.nan, None
    mW = (t_fbg >= t0 - 120.0) & (t_fbg <= tf + 120.0)
    if mW.sum() < 10:
        return np.nan, None
    sub = pd.Series(fbg_mK[mW]).rolling(n_win, center=True, min_periods=1).mean().values
    f = np.interp(tT, t_fbg[mW] - lag, sub)
    f = f - np.mean(f)
    return np.sqrt(np.mean((f - T_mK) ** 2)), f


print("Processing DW-3 ROOT files...", flush=True)
rows, curves = [], []
lag_report = []

for run in CONFIG:
    print(f"  {run['run_id']} ...", flush=True)
    with uproot.open(run['file']) as f:
        peak = f['peak'].arrays(['t', 'wav'], library='np')
        temp = f['temp'].arrays(['t', 'temp'], library='np')

    t_temp = np.asarray(temp['t'], dtype=float).reshape(-1)
    temp_ref = np.asarray(temp['temp'][:, RTD_IDX], dtype=float)
    t_peak = np.asarray(peak['t'][:, 0], dtype=float) + run['shift']
    wav = peak['wav']
    y, m, d = run['date']

    # Plateau windows (for the per-plateau glitch filter)
    win = [(epoch(y, m, d, a) - 5.0, epoch(y, m, d, b) + 5.0) for _, a, b in run['plateaus']]

    def clean_pol(arr):
        """Same glitch filter as the previously validated DW-3 script:
        global clamp +-250 pm around the median + 3.5-sigma MAD clip inside each plateau."""
        c = arr.astype(float).copy()
        c[~np.isfinite(c) | (c < 1500.0)] = np.nan
        if np.sum(np.isfinite(c)) > 100:
            c[np.abs(c - np.nanmedian(c)) > 0.25] = np.nan
        for ts0, ts1 in win:
            mk = (t_peak >= ts0) & (t_peak <= ts1)
            sub = c[mk]
            if np.sum(np.isfinite(sub)) > 10:
                med = np.nanmedian(sub)
                mad = np.nanmedian(np.abs(sub - med))
                lim = max(0.012, 3.5 * 1.4826 * mad)
                sub[np.abs(sub - med) > lim] = np.nan
                c[mk] = sub
        return c

    # Per-sensor FBG series in mK (mean of both cleaned polarizations)
    fbg = []
    for s in range(N_SENSORS):
        p0 = clean_pol(wav[:, 0, s] * 1e9)
        p1 = clean_pol(wav[:, 1, s] * 1e9)
        with np.errstate(all='ignore'):
            w = np.nanmean(np.vstack([p0, p1]), axis=0)
        good = np.isfinite(w)
        tg, wg = t_peak[good], w[good]
        n_win = max(1, int(round(1.0 / np.median(np.diff(tg))))) if len(tg) > 10 else 1
        fbg.append((tg, (wg - np.mean(wg)) * 1000.0 / (run['sens'][s] / 1000.0) if len(wg) else wg, n_win))
        print(f"    Sensor {s+1}: {good.sum()} valid samples after glitch filter "
              f"({100*(1-good.sum()/len(w)):.1f}% removed)", flush=True)

    # Build RTD plateau data
    plats = []
    for name, a, b in run['plateaus']:
        t0, tf = epoch(y, m, d, a), epoch(y, m, d, b)
        t0_act = t0 + (120.0 if (tf - t0) > 240 else 30.0)  # same trimming as POLY-2
        mT = (t_temp >= t0_act) & (t_temp <= tf) & (temp_ref > 50.0)
        tT, T_raw = t_temp[mT], temp_ref[mT]
        if len(tT) < 15:
            print(f"    {name}: too few RTD points, skipped", flush=True)
            continue
        t_min = (tT - t0_act) / 60.0
        T_mK = (T_raw - np.mean(T_raw)) * 1000.0
        n_knots = max(1, int(round((t_min[-1] - t_min[0]) / 2.5)))
        knots = np.linspace(t_min[1], t_min[-2], n_knots + 2)[1:-1]
        spl = splev(t_min, splrep(t_min, T_mK, k=3, t=knots))
        plats.append(dict(name=name, t0=t0, tf=tf, tT=tT, t_min=t_min, T_mK=T_mK,
                          T_mean=np.mean(T_raw), spl=spl,
                          rms_spl=np.std(T_mK - spl), PTP=np.ptp(T_mK)))

    # Thermal lag: set to 0.0 s (relying exclusively on TIME_SHIFT from notebook)
    best_lags = [0.0] * N_SENSORS
    lag_report.append((run['run_id'], 'all', 0.0))

    for p in plats:
        row = dict(run=run['run_id'], name=p['name'], T_mean=p['T_mean'],
                   rms_spl=p['rms_spl'], PTP=p['PTP'],
                   good=bool(p['rms_spl'] <= SMOOTH_THR and p['PTP'] < PTP_THR))
        cur = dict(row, t_min=p['t_min'], T_mK=p['T_mK'], spl=p['spl'])
        for s in range(N_SENSORS):
            tg, fm, nw = fbg[s]
            rms, frel = tracking_rms(p['tT'], p['T_mK'], tg, fm, p['t0'], p['tf'], best_lags[s], nw)
            row[f'fbg_rms_s{s+1}'] = rms
            row[f'lag_s{s+1}'] = best_lags[s]
            cur[f'fbg_s{s+1}'] = frel
            cur[f'fbg_rms_s{s+1}'] = rms
        rows.append(row)
        curves.append(cur)

df = pd.DataFrame(rows)
df.to_csv(os.path.join(OUTPUT_DIR, "dw3_smoothness_results.csv"), index=False)

print("\nOptimal thermal lags (s):")
for r, s, l in lag_report:
    print(f"  {r}  Sensors {s}: {l:+.1f}")
print(f"\nTotal plateaus: {len(df)} | Good (rms_spl <= {SMOOTH_THR} mK): {int(df.good.sum())}")
print(df[['run', 'name', 'rms_spl', 'PTP'] + [f'fbg_rms_s{s+1}' for s in range(N_SENSORS)] + ['good']]
      .round(2).to_string(index=False))
for s in range(N_SENSORS):
    k = f'fbg_rms_s{s+1}'
    g = df[df.good][k]
    print(f"Sensor {s+1}: r = {df.rms_spl.corr(df[k]):.3f} | good plateaus mean RMS = "
          f"{g.mean():.2f} +/- {g.std():.2f} mK (N={len(g)}) | all mean = {df[k].mean():.2f} mK")

# ---------------------------------------------------------------------------
# 1) Per-sensor diagnostic grids
# ---------------------------------------------------------------------------
plt.rcParams.update({"font.size": 8.0, "font.family": "sans-serif", "axes.titlesize": 8.5,
                     "xtick.labelsize": 7.0, "ytick.labelsize": 7.0})
GREEN, RED = "#2b9348", "#d90429"

for s in range(N_SENSORS):
    key = f'fbg_s{s+1}'
    rk = f'fbg_rms_s{s+1}'
    n = len(curves)
    ncols = 5
    nrows = int(np.ceil((n + 1) / ncols))
    fig, axes = plt.subplots(nrows, ncols, figsize=(19, 3.3 * nrows), dpi=250)
    axes = axes.flatten()
    for i, c in enumerate(curves):
        ax = axes[i]
        col = GREEN if c['good'] else RED
        ax.plot(c['t_min'], c['T_mK'], color='#2b2d42', lw=1.4, label='RTD-6')
        ax.plot(c['t_min'], c['spl'], color=col, lw=1.6, ls='-', alpha=0.9, label='RTD spline')
        if c[key] is not None:
            ax.plot(c['t_min'], c[key], color='#f77f00', lw=1.0, ls='--', alpha=0.9, label=f'FBG S{s+1}')
        for sp in ax.spines.values():
            sp.set_edgecolor(col); sp.set_linewidth(2.0)
        fbg_rms_str = f"FBG RMS={c[rk]:.2f} mK" if not np.isnan(c[rk]) else "Only 3 FBGs in R1"
        ax.set_title(f"{c['name']}  T={c['T_mean']:.2f} K\n"
                     f"spline RMS={c['rms_spl']:.2f} mK | {fbg_rms_str}",
                     color=col, fontweight='bold')
        ax.set_xlabel('t (min)'); ax.set_ylabel(r'$\Delta T$ (mK)')
        ax.grid(True, ls=':', alpha=0.5)
        if i == 0:
            ax.legend(fontsize=6.5, loc='upper right')
    sub = df[df[rk].notna()]
    g = sub[sub.good][rk]
    r1_note = "Run 1: Only 3 FBGs measured\nEvaluated (R2 & R3): 14\n" if s == 3 else f"Plateaus: {len(sub)}\n"
    txt = (f"DW-3 (ORMOCER-T 200 µm)\nSensor {s+1}\n\n"
           f"{r1_note}"
           f"Good (green): {int(sub.good.sum())}\n"
           f"Drifting (red): {int((~sub.good).sum())}\n\n"
           f"FBG RMS good (mean): {g.mean():.2f} ± {g.std():.2f} mK\n"
           f"FBG RMS all (median): {sub[rk].median():.2f} mK\n"
           f" (all mean: {sub[rk].mean():.2f} mK)\n\n"
           f"Criterion (color only):\n1. spline RMS ≤ {SMOOTH_THR} mK\n2. PTP < {PTP_THR:.0f} mK")
    axes[n].axis('off')
    axes[n].text(0.5, 0.5, txt, ha='center', va='center', fontsize=9, fontweight='bold', color='#023047',
                 bbox=dict(boxstyle='round,pad=0.8', facecolor='#f8f9fa', edgecolor='#023047', lw=1.5))
    for j in range(n + 1, len(axes)):
        axes[j].axis('off')
    st = plt.suptitle(f"DW-3 Sensor {s+1}: Plateau Diagnostic Grid with RTD Smoothing Spline\n"
                      f"Green = good plateau (spline RMS ≤ {SMOOTH_THR} mK and PTP < {PTP_THR:.0f} mK) | Red = drifting plateau (spline RMS > {SMOOTH_THR} mK or PTP ≥ {PTP_THR:.0f} mK, no cut)",
                      fontsize=12.5, fontweight='bold', y=0.98)
    plt.tight_layout(rect=[0, 0.01, 1, 0.94])
    out = os.path.join(OUTPUT_DIR, f"dw3_sensor{s+1}_splines_diagnostic_grid")
    plt.savefig(out + ".png", bbox_inches='tight', pad_inches=0.2, bbox_extra_artists=[st]); plt.savefig(out + ".pdf", bbox_inches='tight', pad_inches=0.2, bbox_extra_artists=[st])
    plt.savefig(os.path.join(BRAIN_DIR, f"dw3_sensor{s+1}_splines_diagnostic_grid.png"), bbox_inches='tight')
    plt.close()
    print(f"Saved {out}.png/.pdf", flush=True)

# ---------------------------------------------------------------------------
# 2) Scatter: Tracking RMS vs RTD smoothness, one panel per sensor
# ---------------------------------------------------------------------------
plt.rcParams.update({"font.size": 10.0, "axes.titlesize": 11.0, "axes.labelsize": 10.5,
                     "xtick.labelsize": 9.5, "ytick.labelsize": 9.5})
markers = {CONFIG[0]['run_id']: 'o', CONFIG[1]['run_id']: 's', CONFIG[2]['run_id']: '^'}
fig, axes = plt.subplots(1, 4, figsize=(22, 5.6), dpi=300)
axes = axes.flatten()
xmax = max(df.rms_spl.max() * 1.15, 2.5)
for s in range(N_SENSORS):
    ax = axes[s]
    k = f'fbg_rms_s{s+1}'
    for _, r in df.iterrows():
        ax.scatter(r.rms_spl, r[k], marker=markers[r.run], s=100 if r.good else 80,
                   color=GREEN if r.good else RED, edgecolor='#004b23' if r.good else '#6a040f',
                   lw=1.1, alpha=0.95 if r.good else 0.8, zorder=4 if r.good else 3)
        ax.annotate(r['name'], (r.rms_spl, r[k]), xytext=(5, 3), textcoords='offset points',
                    fontsize=7, color='#1f2937')
    ax.axvline(SMOOTH_THR, color='#023047', ls=':', lw=2.0)
    ax.axhline(5.0, color='#6c757d', ls='--', lw=1.4)
    r_val = df.rms_spl.corr(df[k])
    ax.set_title(f"({'abcd'[s]}) DW-3 Sensor {s+1}: r = {r_val:.2f}", fontweight='bold')
    ax.set_xlabel('RTD Spline Residual RMS: Non-Smoothness (mK)', fontweight='bold')
    ax.set_ylabel(r'Tracking RMS: $\mathrm{RMS}(T_{\mathrm{FBG}} - T_{\mathrm{RTD}})$ (mK)', fontweight='bold')
    ax.set_xlim(0, xmax)
    ax.set_ylim(0, max(df[k].max() * 1.15, 8.0))
    ax.grid(True, ls=':', alpha=0.6)

legend = [
    Line2D([0], [0], marker='s', color='w', markerfacecolor=GREEN, markeredgecolor='#004b23', markersize=10,
           label=rf'Good plateau ($\sigma_{{spl}} \leq {SMOOTH_THR}$ mK and $\mathrm{{PTP}} < 150$ mK)'),
    Line2D([0], [0], marker='s', color='w', markerfacecolor=RED, markeredgecolor='#6a040f', markersize=9,
           label=rf'Drifting plateau ($\sigma_{{spl}} > {SMOOTH_THR}$ mK or $\mathrm{{PTP}} \geq 150$ mK)'),
    Line2D([0], [0], color='#023047', ls=':', lw=2.0, label=f'RTD stability benchmark ({SMOOTH_THR} mK)'),
    Line2D([0], [0], color='#6c757d', ls='--', lw=1.4, label='Target resolution (5.0 mK)'),
] + [Line2D([0], [0], marker=mk, color='w', markerfacecolor='#555555', markersize=8, label=rid)
     for rid, mk in markers.items()]
st = plt.suptitle("DW-3 Fiber (ORMOCER-T 200 µm): Tracking RMS vs. RTD Smoothness per Sensor (no cuts)",
                  fontsize=13.5, fontweight='bold', y=0.985)
plt.tight_layout(rect=[0, 0.16, 1, 0.95])
leg_obj = fig.legend(handles=legend, loc='lower center', ncol=4, framealpha=0.95, fontsize=9.0, bbox_to_anchor=(0.5, 0.02))
out = os.path.join(OUTPUT_DIR, "dw3_smoothness_no_cuts")
plt.savefig(out + ".png", bbox_inches='tight', pad_inches=0.2, bbox_extra_artists=[leg_obj, st]); plt.savefig(out + ".pdf", bbox_inches='tight', pad_inches=0.2, bbox_extra_artists=[leg_obj, st])
plt.savefig(os.path.join(BRAIN_DIR, "dw3_smoothness_no_cuts.png"), bbox_inches='tight')
plt.close()
print(f"Saved {out}.png/.pdf", flush=True)
print("DONE", flush=True)
