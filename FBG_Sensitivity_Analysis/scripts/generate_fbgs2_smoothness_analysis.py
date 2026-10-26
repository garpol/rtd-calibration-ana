#!/usr/bin/env python3
"""
FBGS-2 (ORMOCER, 200 um) smoothness / tracking analysis.

Pipeline identical to POLY-2 and DW-3:
  - Curated manual plateaus (8 in Run 1, 9 in Run 2, 8 in Run 3 = 25 plateaus total)
  - All runs span ~76.5 K to ~92.0 K
  - RTD spline (1 knot every 2.5 min) -> rms_spl = "non-smoothness" of the bath
  - FBG (mean of both polarizations, 1 s rolling window) converted to mK
  - Tracking RMS = RMS(T_FBG - T_RTD) after removing the plateau mean
  - Colour criterion (NOT a cut): good plateau if rms_spl <= 1.5 mK and PTP < 150 mK
  - Thermal lag = 0.0 s strictly (relying solely on official TIME_SHIFT from notebooks)

Configuration:
  - RTD reference: RTD_REF_IDX = 7 (RTD 8 / Capsule RTD)
  - TIME_SHIFT:
      Run 1 (23/04/2026): 7080.0 s (2h - 120s)
      Run 2 (27/04/2026): 14267.0 s (4h - 133s)
      Run 3 (28/04/2026): 14270.0 s (4h - 130s)
  - Sensitivities:
      Run 1: [7.014, 7.119, 7.078, 7.081] pm/K
      Run 2: [7.131, 7.157, 7.288, 7.300] pm/K
      Run 3: [7.218, 7.186, 7.496, 7.605] pm/K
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

SMOOTH_THR = 1.5   # mK, same criterion as PEEK-4 / POLY-2 / DW-3 (colour only, no cut)
PTP_THR = 150.0    # mK
N_SENSORS = 4
RTD_IDX = 7        # Capsule RTD (RTD 8 in 1-based indexing)

CONFIG = [
    {
        'run_id': 'Run 1 (23/04/26)',
        'file': '/eos/user/j/jcapotor/FBGdata/ROOTFiles/pressure_setup/20260423.root',
        'date': (2026, 4, 23),
        'shift': 7080.0,
        'sens': [7.014, 7.119, 7.078, 7.081],
        'plateaus': [
            ('P1_R1', '14:12:00', '14:20:00'),
            ('P2_R1', '14:32:00', '14:40:00'),
            ('P3_R1', '14:56:00', '15:04:00'),
            ('P4_R1', '15:15:00', '15:23:00'),
            ('P5_R1', '15:38:00', '15:46:00'),
            ('P6_R1', '15:59:00', '16:07:00'),
            ('P7_R1', '16:43:00', '16:51:00'),
            ('P8_R1', '17:17:00', '17:25:00'),
        ]
    },
    {
        'run_id': 'Run 2 (27/04/26)',
        'file': '/eos/user/j/jcapotor/FBGdata/ROOTFiles/pressure_setup/20260427.root',
        'date': (2026, 4, 27),
        'shift': 14267.0,
        'sens': [7.131, 7.157, 7.288, 7.300],
        'plateaus': [
            ('P1_R2', '13:31:00', '13:37:00'),
            ('P2_R2', '13:56:00', '14:02:00'),
            ('P3_R2', '14:16:00', '14:22:00'),
            ('P4_R2', '14:39:00', '14:45:00'),
            ('P5_R2', '15:03:00', '15:09:00'),
            ('P6_R2', '15:16:00', '15:22:00'),
            ('P7_R2', '15:29:00', '15:35:00'),
            ('P8_R2', '15:49:00', '15:55:00'),
            ('P9_R2', '16:15:00', '16:21:00'),
        ]
    },
    {
        'run_id': 'Run 3 (28/04/26)',
        'file': '/eos/user/j/jcapotor/FBGdata/ROOTFiles/pressure_setup/20260428.root',
        'date': (2026, 4, 28),
        'shift': 14270.0,
        'sens': [7.218, 7.186, 7.496, 7.605],
        'plateaus': [
            ('P1_R3', '13:17:00', '13:28:00'),
            ('P2_R3', '13:42:00', '13:53:00'),
            ('P3_R3', '14:03:00', '14:14:00'),
            ('P4_R3', '14:25:00', '14:36:00'),
            ('P5_R3', '14:59:00', '15:10:00'),
            ('P6_R3', '15:30:00', '15:41:00'),
            ('P7_R3', '15:54:00', '16:05:00'),
            ('P8_R3', '16:27:00', '16:38:00'),
        ]
    },
]


def epoch(y, m, d, hhmmss):
    parts = hhmmss.split(':')
    h, mn = int(parts[0]), int(parts[1])
    s = float(parts[2]) if len(parts) > 2 else 0.0
    dt = datetime.datetime(y, m, d, h, mn, int(s), int((s - int(s)) * 1e6), tzinfo=datetime.timezone.utc)
    return dt.timestamp()


def tracking_rms(tT, T_mK, t_fbg, fbg_mK, t0, tf, lag, n_win):
    mW = (t_fbg >= t0 - 30.0) & (t_fbg <= tf + 30.0)
    if np.sum(mW) < 10:
        return np.nan, None
    sub = pd.Series(fbg_mK[mW]).rolling(n_win, center=True, min_periods=1).mean().values
    f = np.interp(tT, t_fbg[mW] - lag, sub)
    f = f - np.mean(f)
    return np.sqrt(np.mean((f - T_mK) ** 2)), f


print("Processing FBGS-2 ROOT files with refined manual plateaus...", flush=True)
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

    # Plateau windows (for per-plateau glitch filtering)
    win = [(epoch(y, m, d, a) - 5.0, epoch(y, m, d, b) + 5.0) for _, a, b in run['plateaus']]

    def clean_pol(arr):
        """Clamp +-250 pm around median + 3.5-sigma MAD clip inside each plateau."""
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
        print(f"    Sensor {s}: {good.sum()} valid samples after glitch filter "
              f"({100*(1-good.sum()/len(w)):.1f}% removed)", flush=True)

    # Build RTD plateau data
    plats = []
    for name, a, b in run['plateaus']:
        t0, tf = epoch(y, m, d, a), epoch(y, m, d, b)
        mT = (t_temp >= t0) & (t_temp <= tf) & (temp_ref > 50.0)
        tT, T_raw = t_temp[mT], temp_ref[mT]
        if len(tT) < 15:
            print(f"    {name}: too few RTD points, skipped", flush=True)
            continue
        t_min = (tT - t0) / 60.0
        T_mK = (T_raw - np.mean(T_raw)) * 1000.0
        n_knots = max(1, int(round((t_min[-1] - t_min[0]) / 2.5)))
        knots = np.linspace(t_min[1], t_min[-2], n_knots + 2)[1:-1]
        spl = splev(t_min, splrep(t_min, T_mK, k=3, t=knots))
        plats.append(dict(name=name, t0=t0, tf=tf, tT=tT, t_min=t_min, T_mK=T_mK,
                          T_mean=np.mean(T_raw), spl=spl,
                          rms_spl=np.std(T_mK - spl), PTP=np.ptp(T_mK)))

    # Thermal lag: set to 0.0 s strictly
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
            row[f'fbg_rms_s{s}'] = rms
            row[f'lag_s{s}'] = best_lags[s]
            cur[f'fbg_s{s}'] = frel
            cur[f'fbg_rms_s{s}'] = rms
        rows.append(row)
        curves.append(cur)

df = pd.DataFrame(rows)
df.to_csv(os.path.join(OUTPUT_DIR, "fbgs2_smoothness_results.csv"), index=False)

print(f"\nTotal plateaus: {len(df)} | Good (rms_spl <= {SMOOTH_THR} mK): {int(df.good.sum())}")
print(df[['run', 'name', 'T_mean', 'rms_spl', 'PTP'] + [f'fbg_rms_s{s}' for s in range(N_SENSORS)] + ['good']]
      .round(2).to_string(index=False))
for s in range(N_SENSORS):
    k = f'fbg_rms_s{s}'
    g = df[df.good][k]
    print(f"Sensor {s}: r = {df.rms_spl.corr(df[k]):.3f} | good plateaus mean RMS = "
          f"{g.mean():.2f} +/- {g.std():.2f} mK (N={len(g)}) | all mean = {df[k].mean():.2f} mK")

# ---------------------------------------------------------------------------
# 1) Per-sensor diagnostic grids
# ---------------------------------------------------------------------------
plt.rcParams.update({"font.size": 8.0, "font.family": "sans-serif", "axes.titlesize": 8.5,
                     "xtick.labelsize": 7.0, "ytick.labelsize": 7.0})
GREEN, RED = "#2b9348", "#d90429"

for s in range(N_SENSORS):
    key = f'fbg_s{s}'
    rk = f'fbg_rms_s{s}'
    n = len(curves)
    ncols = 5
    nrows = int(np.ceil((n + 1) / ncols))
    fig, axes = plt.subplots(nrows, ncols, figsize=(19, 3.3 * nrows), dpi=250)
    axes = axes.flatten()
    for i, c in enumerate(curves):
        ax = axes[i]
        col = GREEN if c['good'] else RED
        ax.plot(c['t_min'], c['T_mK'], color='#2b2d42', lw=1.4, label='RTD 8 (Capsule)')
        ax.plot(c['t_min'], c['spl'], color=col, lw=1.6, ls='-', alpha=0.9, label='RTD spline')
        if c[key] is not None:
            ax.plot(c['t_min'], c[key], color='#f77f00', lw=1.0, ls='--', alpha=0.9, label=f'FBG Sensor {s}')
        for sp in ax.spines.values():
            sp.set_edgecolor(col); sp.set_linewidth(2.0)
        ax.set_title(f"{c['name']}  T={c['T_mean']:.2f} K\n"
                     f"spline RMS={c['rms_spl']:.2f} mK | FBG RMS={c[rk]:.2f} mK",
                     color=col, fontweight='bold')
        ax.set_xlabel('t (min)'); ax.set_ylabel(r'$\Delta T$ (mK)')
        ax.grid(True, ls=':', alpha=0.5)
        if i == 0:
            ax.legend(fontsize=6.5, loc='upper right')
    sub = df
    g = sub[sub.good][rk]
    txt = (f"FBGS-2 (ORMOCER 200 µm)\nSensor {s}\n\n"
           f"Plateaus: {len(sub)}\n"
           f"Good (green): {int(sub.good.sum())}\n"
           f"Drifting (red): {int((~sub.good).sum())}\n\n"
           f"FBG RMS good (mean): {g.mean():.2f} ± {g.std():.2f} mK\n"
           f"FBG RMS all (median): {sub[rk].median():.2f} mK\n"
           f" (all mean: {sub[rk].mean():.2f} mK)\n\n"
           f"Criterion (color only):\n1. spline RMS ≤ {SMOOTH_THR} mK\n2. PTP < {PTP_THR:.0f} mK")
    axes[n].axis('off')
    axes[n].text(0.5, 0.5, txt, ha='center', va='center', fontsize=7.8, fontweight='bold', color='#023047',
                 bbox=dict(boxstyle='round,pad=0.4', facecolor='#f8f9fa', edgecolor='#023047', lw=1.5))
    for j in range(n + 1, len(axes)):
        axes[j].axis('off')
    st = plt.suptitle(f"FBGS-2 Sensor {s}: Plateau Diagnostic Grid with RTD Smoothing Spline\n"
                      f"Green = good plateau (spline RMS ≤ {SMOOTH_THR} mK and PTP < {PTP_THR:.0f} mK) | Red = drifting plateau (spline RMS > {SMOOTH_THR} mK or PTP ≥ {PTP_THR:.0f} mK, no cut)",
                      fontsize=12.5, fontweight='bold', y=0.98)
    plt.tight_layout(rect=[0, 0.01, 1, 0.94])
    out = os.path.join(OUTPUT_DIR, f"fbgs2_sensor{s}_splines_diagnostic_grid")
    plt.savefig(out + ".png", bbox_inches='tight', pad_inches=0.2, bbox_extra_artists=[st]); plt.savefig(out + ".pdf", bbox_inches='tight', pad_inches=0.2, bbox_extra_artists=[st])
    plt.savefig(os.path.join(BRAIN_DIR, f"fbgs2_sensor{s}_splines_diagnostic_grid.png"), bbox_inches='tight')
    plt.close()
    print(f"Saved {out}.png/.pdf", flush=True)

# ---------------------------------------------------------------------------
# 2) Scatter: Tracking RMS vs RTD smoothness, one panel per sensor (Sensors 0 to 3)
# ---------------------------------------------------------------------------
plt.rcParams.update({"font.size": 10.0, "axes.titlesize": 11.0, "axes.labelsize": 10.5,
                     "xtick.labelsize": 9.5, "ytick.labelsize": 9.5})
markers = {CONFIG[0]['run_id']: 'o', CONFIG[1]['run_id']: 's', CONFIG[2]['run_id']: '^'}
fig, axes = plt.subplots(2, 2, figsize=(15, 11), dpi=300)
axes = axes.flatten()
xmax = max(df.rms_spl.max() * 1.25, 2.0)
for s in range(N_SENSORS):
    ax = axes[s]
    k = f'fbg_rms_s{s}'
    for _, r in df.iterrows():
        ax.scatter(r.rms_spl, r[k], marker=markers[r.run], s=100 if r.good else 80,
                   color=GREEN if r.good else RED, edgecolor='#004b23' if r.good else '#6a040f',
                   lw=1.1, alpha=0.95 if r.good else 0.8, zorder=4 if r.good else 3)
        ax.annotate(r['name'], (r.rms_spl, r[k]), xytext=(5, 3), textcoords='offset points',
                    fontsize=7, color='#1f2937')
    ax.axvline(SMOOTH_THR, color='#023047', ls=':', lw=2.0)
    ax.axhline(5.0, color='#6c757d', ls='--', lw=1.4)
    r_val = df.rms_spl.corr(df[k])
    ax.set_title(f"({'abcd'[s]}) FBGS-2 Sensor {s}: r = {r_val:.2f}", fontweight='bold')
    ax.set_xlabel('RTD Spline Residual RMS: Non-Smoothness (mK)', fontweight='bold')
    ax.set_ylabel(r'Tracking RMS: $\mathrm{RMS}(T_{\mathrm{FBG}} - T_{\mathrm{RTD}})$ (mK)', fontweight='bold')
    ax.set_xlim(0, xmax)
    ax.set_ylim(0, max(df[k].max() * 1.2, 5.0))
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
st = plt.suptitle("FBGS-2 Fiber (ORMOCER 200 µm): Tracking RMS vs. RTD Smoothness per Sensor (no cuts)",
                  fontsize=13.5, fontweight='bold', y=0.985)
plt.tight_layout(rect=[0, 0.14, 1, 0.95])
leg_obj = fig.legend(handles=legend, loc='lower center', ncol=4, framealpha=0.95, fontsize=9.0, bbox_to_anchor=(0.5, 0.01))
out = os.path.join(OUTPUT_DIR, "fbgs2_smoothness_no_cuts")
plt.savefig(out + ".png", bbox_inches='tight', pad_inches=0.2, bbox_extra_artists=[leg_obj, st]); plt.savefig(out + ".pdf", bbox_inches='tight', pad_inches=0.2, bbox_extra_artists=[leg_obj, st])
plt.savefig(os.path.join(BRAIN_DIR, "fbgs2_smoothness_no_cuts.png"), bbox_inches='tight')
plt.close()
print(f"Saved {out}.png/.pdf", flush=True)
print("ALL DONE SUCCESSFULLY!", flush=True)
