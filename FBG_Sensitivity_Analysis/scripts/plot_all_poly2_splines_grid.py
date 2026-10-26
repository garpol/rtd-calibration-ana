#!/usr/bin/env python3
import os
import datetime
import numpy as np
import pandas as pd
import uproot
from scipy.interpolate import splrep, splev
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

OUTPUT_DIR = "/afs/cern.ch/user/v/vgarciap/rtd-calibration-ana/FBG_Sensitivity_Analysis/figures"

CONFIG = [
    {
        'run_id': 'Run 1 (30/04/26)',
        'file': '/eos/user/j/jcapotor/FBGdata/ROOTFiles/pressure_setup/20260430.root',
        'date': (2026, 4, 30),
        'shift': 14280.0,
        'rtd_idx': 7,
        'sens_s1': 3.62,
        'lag': 17.5,
        'plateaus': [
            ('P1_R1', '12:47:00', '12:55:00'),
            ('P2_R1', '13:11:00', '13:19:00'),
            ('P3_R1', '13:28:00', '13:36:00'),
            ('P4_R1', '13:54:00', '14:02:00'),
            ('P5_R1', '14:16:00', '14:24:00'),
            ('P6_R1', '14:44:00', '14:52:00'),
            ('P7_R1', '15:18:00', '15:26:00'),
            ('P8_R1', '15:44:00', '15:52:00'),
            ('P9_R1', '15:56:00', '16:04:00'),
        ]
    },
    {
        'run_id': 'Run 2 (11/05/26)',
        'file': '/eos/user/j/jcapotor/FBGdata/ROOTFiles/pressure_setup/20260511.root',
        'date': (2026, 5, 11),
        'shift': 14290.0,
        'rtd_idx': 7,
        'sens_s1': 3.614,
        'lag': 17.5,
        'plateaus': [
            ('P1_R2', '12:45:00', '13:06:00'),
            ('P2_R2', '13:27:00', '13:36:00'),
            ('P3_R2', '13:53:00', '14:11:00'),
            ('P4_R2', '14:29:00', '14:32:00'),
            ('P5_R2', '14:57:00', '15:10:00'),
            ('P6_R2', '15:30:00', '15:55:00'),
            ('P7_R2', '16:05:00', '16:15:00'),
        ]
    },
    {
        'run_id': 'Run 3 (12/05/26)',
        'file': '/eos/user/j/jcapotor/FBGdata/ROOTFiles/pressure_setup/20260512.root',
        'date': (2026, 5, 12),
        'shift': 14290.0,
        'rtd_idx': 7,
        'sens_s1': 3.696,
        'lag': 17.5,
        'plateaus': [
            ('P1_R3', '12:47:00', '12:54:00'),
            ('P2_R3', '13:22:00', '13:29:00'),
            ('P3_R3', '13:57:00', '14:04:00'),
            ('P4_R3', '14:11:00', '14:18:00'),
            ('P5_R3', '14:27:00', '14:34:00'),
            ('P6_R3', '14:43:00', '14:50:00'),
            ('P7_R3', '15:07:00', '15:14:00'),
        ]
    }
]

plateau_data = []

for run in CONFIG:
    with uproot.open(run['file']) as f:
        peak_data = f['peak'].arrays(['t', 'wav'], library='np')
        temp_data = f['temp'].arrays(['t', 'temp'], library='np')

    t_temp = np.asarray(temp_data['t'], dtype=float).reshape(-1)
    t_peak = np.asarray(peak_data['t'][:, 0], dtype=float) + run['shift']
    temp_ref = np.asarray(temp_data['temp'][:, run['rtd_idx']], dtype=float)
    
    # Sensor 1 (lambda ~ 1563.5 nm)
    wav_s1 = (peak_data['wav'][:, 0, 1] * 1e9 + peak_data['wav'][:, 1, 1] * 1e9) / 2.0
    good = (wav_s1 > 1500) & np.isfinite(wav_s1)
    t_peak, wav_s1 = t_peak[good], wav_s1[good]

    dt_fbg = np.median(np.diff(t_peak))
    n_win = max(1, int(round(1.0 / dt_fbg)))
    fbg_mK_all = (wav_s1 - np.mean(wav_s1)) * 1000.0 / (run['sens_s1'] / 1000.0)
    y, m, d = run['date']

    for name, t_start_str, t_end_str in run['plateaus']:
        h0, m0, s0 = map(int, t_start_str.split(':'))
        hf, mf, sf = map(int, t_end_str.split(':'))
        t0 = (datetime.datetime(y, m, d, h0, m0, s0) - datetime.datetime(1970, 1, 1)).total_seconds()
        tf = (datetime.datetime(y, m, d, hf, mf, sf) - datetime.datetime(1970, 1, 1)).total_seconds()
        
        dur = tf - t0
        t0_act = t0 + (120.0 if dur > 240 else 30.0)

        mT = (t_temp >= t0_act) & (t_temp <= tf)
        tT = t_temp[mT]
        T_raw = temp_ref[mT]
        if len(tT) < 15:
            continue

        t_min = (tT - t0_act) / 60.0
        T_mK = (T_raw - np.mean(T_raw)) * 1000.0

        mW = (t_peak >= t0 - 120.0) & (t_peak <= tf + 120.0)
        tW = t_peak[mW]
        fbg_sub = pd.Series(fbg_mK_all[mW]).rolling(n_win, center=True, min_periods=1).mean().values
        fbg_at_rtd = np.interp(tT, tW - run['lag'], fbg_sub)
        fbg_rel = fbg_at_rtd - np.mean(fbg_at_rtd)
        fbg_rms = np.sqrt(np.mean((fbg_rel - T_mK)**2))

        # Spline fit
        n_knots = max(1, int(round((t_min[-1] - t_min[0]) / 2.5)))
        knots = np.linspace(t_min[1], t_min[-2], n_knots + 2)[1:-1]
        tck = splrep(t_min, T_mK, k=3, t=knots)
        spl_fit = splev(t_min, tck)
        res_spl = T_mK - spl_fit
        rms_spl = np.std(res_spl)

        is_selected = (rms_spl <= 5.0) and (np.ptp(T_mK) < 150.0)

        plateau_data.append({
            "run": run["run_id"],
            "name": name,
            "T_mean": np.mean(T_raw),
            "PTP": np.ptp(T_mK),
            "t_min": t_min,
            "T_mK": T_mK,
            "spl_fit": spl_fit,
            "fbg_rel": fbg_rel,
            "rms_spl": rms_spl,
            "fbg_rms": fbg_rms,
            "selected": is_selected
        })

print(f"Loaded {len(plateau_data)} plateaus for POLY-2. Generating 4x6 grid...", flush=True)

plt.rcParams.update({
    "font.size": 8.0,
    "font.family": "sans-serif",
    "axes.labelsize": 8.0,
    "axes.titlesize": 8.5,
    "xtick.labelsize": 7.0,
    "ytick.labelsize": 7.0
})

# 23 plateaus -> 4 rows x 6 cols = 24 slots (23 plateaus + 1 summary panel)
fig, axes = plt.subplots(4, 6, figsize=(22, 13), dpi=300)
axes = axes.flatten()

for idx, p in enumerate(plateau_data):
    ax = axes[idx]
    
    # Plot RTD, Spline and FBG
    ax.plot(p["t_min"], p["T_mK"], 'o', color='#2b2d42', markersize=2.0, alpha=0.6, label='RTD Raw')
    ax.plot(p["t_min"], p["spl_fit"], color='#2a9d8f', lw=1.7, label='Spline Fit')
    ax.plot(p["t_min"], p["fbg_rel"], color='#e76f51', lw=1.3, linestyle='--', alpha=0.85, label='FBG Sensor 1')
    
    status_text = "PASS" if p["selected"] else "REJECT"
    status_color = "#2a9d8f" if p["selected"] else "#d90429"
    box_bg = "#e8f5e9" if p["selected"] else "#ffebee"
    
    ax.set_facecolor(box_bg)
    for spine in ax.spines.values():
        spine.set_edgecolor(status_color)
        spine.set_linewidth(1.7)
        
    title_str = f"{p['name']} ({p['T_mean']:.1f} K) - {status_text}\nSpline RMS: {p['rms_spl']:.2f} mK | FBG RMS: {p['fbg_rms']:.2f} mK"
    ax.set_title(title_str, fontweight='bold', color=status_color, fontsize=8.0)
    ax.set_xlabel("Time (min)", labelpad=1)
    ax.set_ylabel(r"$\Delta T$ (mK)", labelpad=1)
    ax.grid(True, linestyle=":", alpha=0.5)
    
    if idx == 0:
        ax.legend(loc='upper right', framealpha=0.85, fontsize=6.5)

# Statistics for Sensor 1
n_total = len(plateau_data)
n_pass = sum(1 for p in plateau_data if p["selected"])
n_fail = n_total - n_pass
pass_fbg_rms = [p["fbg_rms"] for p in plateau_data if p["selected"]]
mean_fbg_rms = np.mean(pass_fbg_rms)
std_fbg_rms = np.std(pass_fbg_rms)

# 24th slot: Summary Box
ax_sum = axes[23]
ax_sum.axis('off')
ax_sum.text(0.05, 0.5, 
            f"POLY-2 (200 µm) SUMMARY:\n\n"
            f"• Coating: Polyimide (200 µm)\n"
            f"• Cryo Sens: S = 3.64 ± 0.02 pm/K\n"
            f"• Displayed: Sensor 1 (1563.5 nm)\n"
            f"• Total Plateaus: {n_total}\n"
            f"• Passed (Green): {n_pass} ({n_pass/n_total*100:.1f}%)\n"
            f"• Rejected (Red): {n_fail} ({n_fail/n_total*100:.1f}%)\n\n"
            f"Passed Plateaus:\n"
            f"• Mean FBG RMS: {mean_fbg_rms:.2f} ± {std_fbg_rms:.2f} mK\n\n"
            f"Stability Criteria:\n"
            f"1. RTD Spline RMS ≤ 5.0 mK\n"
            f"2. Peak-to-Peak ΔT < 150 mK",
            fontsize=9.5, fontweight='bold', color='#023047', va='center',
            bbox=dict(boxstyle='round,pad=0.8', facecolor='#f8f9fa', edgecolor='#023047', lw=1.5))

plt.suptitle("POLY-2 (Polyimide 200 µm, Runs 1, 2, 3): Complete Plateau Diagnostic Grid with Smoothing Spline\n"
             "Green (PASS) = Quiescent Plateaus (Spline RMS ≤ 5.0 mK) | Red (REJECT) = Turbulent/Drifting Plateaus",
             fontsize=13.0, fontweight='bold', y=0.992)

plt.tight_layout(rect=[0, 0.01, 1, 0.965])

out_png = os.path.join(OUTPUT_DIR, "poly2_splines_diagnostic_grid.png")
out_pdf = os.path.join(OUTPUT_DIR, "poly2_splines_diagnostic_grid.pdf")
plt.savefig(out_png, bbox_inches='tight')
plt.savefig(out_pdf, bbox_inches='tight')
plt.savefig("/afs/cern.ch/user/v/vgarciap/.gemini/antigravity-ide/brain/81cafc34-7bab-4d53-9c9d-8bd02d211614/poly2_splines_diagnostic_grid.png", bbox_inches='tight')
print("Successfully generated POLY-2 spline diagnostic grid!", flush=True)
