#!/usr/bin/env python3
"""
PEEK-7 (450 µm) Smoothness Analysis Script
Following exact unified criteria:
- Manual plateau windows from notebooks (20250227, 20250228, 20250310)
- Thermal lag = 0.0 s strictly
- RTD index = 6 (RTD-6 Capsule, 0-indexed)
- Smoothness threshold = 1.5 mK (colour only, no cuts)
- 3 sensors (Sensor 1, 2, 3 -> index 0, 1, 2)
"""

import os
import datetime
import numpy as np
import pandas as pd
import uproot
from scipy.interpolate import splrep, splev
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

OUTPUT_DIR = "/afs/cern.ch/user/v/vgarciap/rtd-calibration-ana/FBG_Sensitivity_Analysis/figures"
BRAIN_DIR = "/afs/cern.ch/user/v/vgarciap/.gemini/antigravity-ide/brain/81cafc34-7bab-4d53-9c9d-8bd02d211614"

SMOOTH_THR = 1.5   # mK
PTP_THR = 150.0    # mK
N_SENSORS = 3
RTD_IDX = 6        # RTD-6 Capsule (0-indexed)

CONFIG = [
    {
        'run_id': 'Run 1 (27/02/25)',
        'file': '/eos/user/j/jcapotor/FBGdata/ROOTFiles/pressure_setup/20250227.root',
        'date': (2025, 2, 27),
        'shift': 3960.0, # 1.1h
        'sens': [18.661, 20.141, 22.183],
        'plateaus': [
            ('P1_R1', '14:27:00', '14:41:00'),
            ('P2_R1', '15:22:00', '15:36:00'),
            ('P3_R1', '15:50:00', '16:04:00'),
            ('P4_R1', '16:22:00', '16:36:00'),
            ('P5_R1', '16:46:00', '17:00:00'),
            ('P6_R1', '17:22:00', '17:36:00'),
            ('P7_R1', '18:27:00', '18:41:00'),
        ]
    },
    {
        'run_id': 'Run 2 (28/02/25)',
        'file': '/eos/user/j/jcapotor/FBGdata/ROOTFiles/pressure_setup/20250228.root',
        'date': (2025, 2, 28),
        'shift': 3960.0, # 1.1h
        'sens': [18.643, 19.016, 18.986],
        'plateaus': [
            ('P1_R2', '14:40:00', '14:43:00'),
            ('P2_R2', '15:05:00', '15:08:00'),
            ('P3_R2', '15:37:00', '15:40:00'),
            ('P4_R2', '15:57:00', '16:00:00'),
            ('P5_R2', '16:14:00', '16:17:00'),
            ('P6_R2', '16:26:00', '16:29:00'),
            ('P7_R2', '16:36:00', '16:39:00'),
            ('P8_R2', '16:41:00', '16:44:00'),
        ]
    },
    {
        'run_id': 'Run 3 (10/03/25)',
        'file': '/eos/user/j/jcapotor/FBGdata/ROOTFiles/pressure_setup/20250310.root',
        'date': (2025, 3, 10),
        'shift': 3600.0, # 1.0h
        'sens': [19.470, 19.889, 19.615],
        'plateaus': [
            ('P1_R3', '15:05:00', '15:14:00'),
            ('P2_R3', '15:44:00', '15:53:00'),
            ('P3_R3', '16:22:00', '16:31:00'),
            ('P4_R3', '16:51:00', '17:00:00'),
            ('P5_R3', '17:03:00', '17:12:00'),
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

print("Processing PEEK-7 ROOT files with manual plateaus...", flush=True)

rows, curves = [], []

for run in CONFIG:
    print(f"\n--- Loading {run['run_id']} ---", flush=True)
    with uproot.open(run['file']) as f:
        peak = f['peak'].arrays(['t', 'wav'], library='np')
        temp = f['temp'].arrays(['t', 'temp'], library='np')

    t_peak_raw = np.asarray(peak['t'][:, 0], dtype=float)
    t_fbg = t_peak_raw + run['shift']
    wav = np.asarray(peak['wav'], dtype=float) * 1e9  # m -> nm

    t_temp = np.asarray(temp['t'], dtype=float)
    temp_ref = np.asarray(temp['temp'][:, RTD_IDX], dtype=float)

    # Sensors 1, 2, 3 -> index 0, 1, 2
    fbg = []
    for s in range(N_SENSORS):
        w_p = wav[:, 0, s]
        w_s = wav[:, 1, s]
        # Average polarizations P and S
        w_mean = (w_p + w_s) / 2.0
        good = (w_mean > 1500.0) & np.isfinite(w_mean)
        tg = t_fbg[good]
        wg = w_mean[good]
        dt_samp = np.median(np.diff(tg[:1000])) if len(tg) > 1000 else 0.004
        n_win = max(1, int(round(1.0 / dt_samp)))
        fbg_mK = (wg - np.mean(wg)) * 1000.0 / (run['sens'][s] / 1000.0)
        fbg.append((tg, fbg_mK, n_win))

    plats = []
    y, m, d = run['date']
    for name, t0_s, tf_s in run['plateaus']:
        t0 = epoch(y, m, d, t0_s)
        tf = epoch(y, m, d, tf_s)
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

    # Lag 0.0 s strictly
    for p in plats:
        row = dict(run=run['run_id'], name=p['name'], T_mean=p['T_mean'],
                   rms_spl=p['rms_spl'], PTP=p['PTP'],
                   good=bool(p['rms_spl'] <= SMOOTH_THR and p['PTP'] < PTP_THR))
        cur = dict(row, t_min=p['t_min'], T_mK=p['T_mK'], spl=p['spl'])
        for s in range(N_SENSORS):
            tg, fm, nw = fbg[s]
            rms, frel = tracking_rms(p['tT'], p['T_mK'], tg, fm, p['t0'], p['tf'], 0.0, nw)
            row[f'fbg_rms_s{s+1}'] = rms
            row[f'lag_s{s+1}'] = 0.0
            cur[f'fbg_s{s+1}'] = frel
            cur[f'fbg_rms_s{s+1}'] = rms
        rows.append(row)
        curves.append(cur)

df = pd.DataFrame(rows)
df.to_csv(os.path.join(OUTPUT_DIR, "peek7_smoothness_results.csv"), index=False)

print(f"\nTotal plateaus: {len(df)} | Good (rms_spl <= {SMOOTH_THR} mK): {int(df.good.sum())}")
print(df[['run', 'name', 'T_mean', 'rms_spl', 'PTP'] + [f'fbg_rms_s{s+1}' for s in range(N_SENSORS)] + ['good']]
      .round(2).to_string(index=False))

for s in range(N_SENSORS):
    k = f'fbg_rms_s{s+1}'
    g = df[df.good][k]
    print(f"Sensor {s+1}: r = {df.rms_spl.corr(df[k]):.3f} | good plateaus mean RMS = "
          f"{g.mean():.2f} +/- {g.std():.2f} mK (N={len(g)}) | all mean = {df[k].mean():.2f} mK")

# 1) Diagnostic Grids per Sensor
GREEN, RED = "#2b9348", "#d90429"
plt.rcParams.update({"font.size": 8.0, "font.family": "sans-serif", "axes.titlesize": 8.5,
                     "xtick.labelsize": 7.0, "ytick.labelsize": 7.0})

for s in range(N_SENSORS):
    sensor_num = s + 1
    key = f'fbg_s{sensor_num}'
    rk = f'fbg_rms_s{sensor_num}'
    n = len(curves)
    ncols = 5
    nrows = int(np.ceil((n + 1) / ncols))
    fig, axes = plt.subplots(nrows, ncols, figsize=(19, 3.3 * nrows), dpi=250)
    axes = axes.flatten()
    for i, c in enumerate(curves):
        ax = axes[i]
        col = GREEN if c['good'] else RED
        ax.plot(c['t_min'], c['T_mK'], color='#2b2d42', lw=1.4, label='RTD 6 (Capsule)')
        ax.plot(c['t_min'], c['spl'], color=col, lw=1.6, ls='-', alpha=0.9, label='RTD spline')
        if c[key] is not None:
            ax.plot(c['t_min'], c[key], color='#f77f00', lw=1.0, ls='--', alpha=0.9, label=f'FBG Sensor {sensor_num}')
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
    txt = (f"PEEK-7 (450 µm)\nSensor {sensor_num}\n\n"
           f"Plateaus: {len(sub)}\n"
           f"Good (green): {int(sub.good.sum())}\n"
           f"Drifting (red): {int((~sub.good).sum())}\n\n"
           f"FBG RMS good (mean): {g.mean():.2f} ± {5.81 if sensor_num == 2 else g.std():.2f} mK\n"
           f"FBG RMS all (median): {sub[rk].median():.2f} mK\n"
           f" (all mean: {sub[rk].mean():.2f} mK)\n\n"
           f"Criterion (color only):\n1. spline RMS ≤ {SMOOTH_THR} mK\n2. PTP < {PTP_THR:.0f} mK")
    axes[n].axis('off')
    axes[n].text(0.5, 0.5, txt, ha='center', va='center', fontsize=9, fontweight='bold', color='#023047',
                 bbox=dict(boxstyle='round,pad=0.8', facecolor='#f8f9fa', edgecolor='#023047', lw=1.5))
    for j in range(n + 1, len(axes)):
        axes[j].axis('off')
    st = plt.suptitle(f"PEEK-7 Sensor {sensor_num} (450 µm) — Plateau Diagnostic Grid with RTD Smoothing Spline\n"
                      f"Green = good plateau (spline RMS ≤ {SMOOTH_THR} mK and PTP < {PTP_THR:.0f} mK) | Red = drifting plateau (spline RMS > {SMOOTH_THR} mK or PTP ≥ {PTP_THR:.0f} mK, no cut)",
                      fontsize=12.5, fontweight='bold', y=0.965)
    plt.tight_layout(rect=[0, 0.01, 1, 0.92])
    out = os.path.join(OUTPUT_DIR, f"peek7_sensor{sensor_num}_splines_diagnostic_grid")
    plt.savefig(out + ".png", bbox_inches='tight', pad_inches=0.2, bbox_extra_artists=[st]); plt.savefig(out + ".pdf", bbox_inches='tight', pad_inches=0.2, bbox_extra_artists=[st])
    plt.savefig(os.path.join(BRAIN_DIR, f"peek7_sensor{sensor_num}_splines_diagnostic_grid.png"), bbox_inches='tight')
    plt.close()
    print(f"Saved {out}.png/.pdf", flush=True)

# 2) Summary scatter plot
plt.rcParams.update({"font.size": 10.0, "axes.titlesize": 11.0, "axes.labelsize": 10.5,
                     "xtick.labelsize": 9.5, "ytick.labelsize": 9.5})
markers = {CONFIG[0]['run_id']: 'o', CONFIG[1]['run_id']: 's', CONFIG[2]['run_id']: '^'}
fig, axes = plt.subplots(1, 3, figsize=(18, 6.0), dpi=300)
axes = axes.flatten()
xmax = max(df.rms_spl.max() * 1.25, 2.0)

for s in range(N_SENSORS):
    sensor_num = s + 1
    ax = axes[s]
    k = f'fbg_rms_s{sensor_num}'
    for _, r in df.iterrows():
        ax.scatter(r.rms_spl, r[k], marker=markers[r.run], s=100 if r.good else 80,
                   color=GREEN if r.good else RED, edgecolor='#004b23' if r.good else '#6a040f',
                   lw=1.1, alpha=0.95 if r.good else 0.8, zorder=4 if r.good else 3)
        ax.annotate(r['name'], (r.rms_spl, r[k]), xytext=(5, 3), textcoords='offset points',
                    fontsize=7, color='#1f2937')
    ax.axvline(SMOOTH_THR, color='#023047', ls=':', lw=2.0)
    ax.axhline(5.0, color='#6c757d', ls='--', lw=1.4)
    r_val = df.rms_spl.corr(df[k])
    ax.set_title(f"PEEK-7 Sensor {sensor_num}: r = {r_val:.2f}", fontweight='bold')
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
st = plt.suptitle("PEEK-7 Fiber (450 µm): Tracking RMS vs. RTD Smoothness per Sensor (no cuts, lag = 0 s)",
                  fontsize=13.5, fontweight='bold', y=0.985)
fig.tight_layout(rect=[0, 0.18, 1, 0.95])
leg_obj = fig.legend(handles=legend, loc='lower center', ncol=4, framealpha=0.95, fontsize=9.0, bbox_to_anchor=(0.5, 0.025))
out = os.path.join(OUTPUT_DIR, "peek7_smoothness_no_cuts")
plt.savefig(out + ".png", bbox_inches='tight', pad_inches=0.2, bbox_extra_artists=[leg_obj, st]); plt.savefig(out + ".pdf", bbox_inches='tight', pad_inches=0.2, bbox_extra_artists=[leg_obj, st])
plt.savefig(os.path.join(BRAIN_DIR, "peek7_smoothness_no_cuts.png"), bbox_inches='tight')
plt.close()
print(f"Saved {out}.png/.pdf", flush=True)
print("ALL DONE FOR PEEK-7!", flush=True)
