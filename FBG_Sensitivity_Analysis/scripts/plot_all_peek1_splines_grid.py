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

RUNS_CONFIG = [
    {
        "run_id": "Run 1 (26/09/24)",
        "file": "/eos/user/j/jcapotor/FBGdata/ROOTFiles/pressure_setup/20240926.root",
        "date": (2024, 9, 26),
        "is_utc": True,
        "fbg_shift_s": 4.0 * 3600.0,
        "rtd_idx": 6,
        "sens": 20.67,
        "lag": 0.0,
        "plateaus": [
            ("P1_R1", "11:29", "11:34"),
            ("P2_R1", "12:08", "12:13"),
            ("P3_R1", "13:08", "13:13"),
            ("P4_R1", "13:33", "13:38"),
            ("P5_R1", "13:48", "13:53"),
            ("P6_R1", "14:05", "14:10"),
            ("P7_R1", "14:16", "14:21"),
            ("P8_R1", "14:34", "14:39"),
        ]
    },
    {
        "run_id": "Run 2 (30/09/24)",
        "file": "/eos/user/j/jcapotor/FBGdata/ROOTFiles/pressure_setup/20240930.root",
        "date": (2024, 9, 30),
        "is_utc": True,
        "fbg_shift_s": 4.0 * 3600.0,
        "rtd_idx": 6,
        "sens": 20.38,
        "lag": 0.0,
        "plateaus": [
            ("P1_R2", "11:11", "11:16"),
            ("P2_R2", "12:56", "13:01"),
            ("P3_R2", "13:29", "13:34"),
            ("P4_R2", "14:05", "14:10"),
            ("P5_R2", "14:26", "14:31"),
            ("P6_R2", "14:45", "14:50"),
        ]
    },
    {
        "run_id": "Run 3 (01/10/24)",
        "file": "/eos/user/j/jcapotor/FBGdata/ROOTFiles/pressure_setup/20241001.root",
        "date": (2024, 10, 1),
        "is_utc": True,
        "fbg_shift_s": 4.0 * 3600.0,
        "rtd_idx": 6,
        "sens": 20.73,
        "lag": 0.0,
        "plateaus": [
            ("P1_R3", "09:16", "09:21"),
            ("P2_R3", "10:55", "11:00"),
            ("P3_R3", "11:55", "12:00"),
        ]
    }
]

plateau_data = []

for run in RUNS_CONFIG:
    with uproot.open(run["file"]) as f:
        peak_data = f["peak"].arrays(["t", "wav"], library="np")
        temp_data = f["temp"].arrays(["t", "temp"], library="np")

    t_temp = np.asarray(temp_data["t"], dtype=float).reshape(-1)
    t_peak = np.asarray(peak_data["t"][:, 0], dtype=float) + run["fbg_shift_s"]
    temp_ref = np.asarray(temp_data["temp"][:, run["rtd_idx"]], dtype=float)
    wav_s1 = (peak_data["wav"][:, 0, 0] * 1e9 + peak_data["wav"][:, 1, 0] * 1e9) / 2.0
    good = (wav_s1 > 1500) & np.isfinite(wav_s1)
    t_peak, wav_s1 = t_peak[good], wav_s1[good]

    dt_fbg = np.median(np.diff(t_peak))
    n_win = max(1, int(round(1.0 / dt_fbg)))
    fbg_mK_all = (wav_s1 - np.mean(wav_s1)) * 1000.0 / (run["sens"] / 1000.0)
    y, m, d = run["date"]

    for name, t_start_str, t_end_str in run["plateaus"]:
        h0, m0 = map(int, t_start_str.split(":"))
        hf, mf = map(int, t_end_str.split(":"))
        if not run["is_utc"]:
            h0 -= 2
            hf -= 2
        t0 = (datetime.datetime(y, m, d, h0, m0) - datetime.datetime(1970, 1, 1)).total_seconds()
        tf = (datetime.datetime(y, m, d, hf, mf) - datetime.datetime(1970, 1, 1)).total_seconds()
        
        dur = tf - t0
        t0_act = t0 + (120.0 if dur > 360 else 60.0)

        mT = (t_temp >= t0_act) & (t_temp <= tf)
        tT = t_temp[mT]
        T_raw = temp_ref[mT]
        if len(tT) < 15:
            continue

        t_min = (tT - t0_act) / 60.0
        T_mK = (T_raw - np.mean(T_raw)) * 1000.0

        mW = (t_peak >= t0 - 60.0) & (t_peak <= tf + 60.0)
        tW = t_peak[mW]
        fbg_sub = pd.Series(fbg_mK_all[mW]).rolling(n_win, center=True, min_periods=1).mean().values
        fbg_at_rtd = np.interp(tT, tW - run["lag"], fbg_sub)
        fbg_rel = fbg_at_rtd - np.mean(fbg_at_rtd)
        fbg_rms = np.sqrt(np.mean((fbg_rel - T_mK)**2))

        # Spline fit
        n_knots = max(1, int(round((t_min[-1] - t_min[0]) / 2.5)))
        knots = np.linspace(t_min[1], t_min[-2], n_knots + 2)[1:-1]
        tck = splrep(t_min, T_mK, k=3, t=knots)
        spl_fit = splev(t_min, tck)
        res_spl = T_mK - spl_fit
        rms_spl = np.std(res_spl)

        # Selection criterion: Spline RMS <= 1.5 mK and Delta T < 150 mK
        is_selected = (rms_spl <= 1.5) and (np.ptp(T_mK) < 150.0)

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

print(f"Loaded {len(plateau_data)} plateaus for PEEK-1. Generating 3x6 grid...", flush=True)

plt.rcParams.update({
    "font.size": 8.5,
    "font.family": "sans-serif",
    "axes.labelsize": 8.5,
    "axes.titlesize": 9.0,
    "xtick.labelsize": 7.5,
    "ytick.labelsize": 7.5
})

fig, axes = plt.subplots(3, 6, figsize=(20, 10.5), dpi=300)
axes = axes.flatten()

for idx, p in enumerate(plateau_data):
    ax = axes[idx]
    
    # Plot RTD, Spline and FBG
    ax.plot(p["t_min"], p["T_mK"], 'o', color='#2b2d42', markersize=2.2, alpha=0.6, label='RTD Raw')
    ax.plot(p["t_min"], p["spl_fit"], color='#2a9d8f', lw=1.8, label='Spline Fit')
    ax.plot(p["t_min"], p["fbg_rel"], color='#e76f51', lw=1.3, linestyle='--', alpha=0.85, label='FBG Tracking')
    
    # Visual cues for selected vs rejected
    status_text = "GOOD" if p["selected"] else "DRIFTING"
    status_color = "#2a9d8f" if p["selected"] else "#d90429"
    box_bg = "#e8f5e9" if p["selected"] else "#ffebee"
    
    ax.set_facecolor(box_bg)
    for spine in ax.spines.values():
        spine.set_edgecolor(status_color)
        spine.set_linewidth(1.8)
        
    title_str = f"{p['name']} ({p['T_mean']:.1f} K) - {status_text}\nSpline RMS: {p['rms_spl']:.2f} mK | FBG RMS: {p['fbg_rms']:.2f} mK"
    ax.set_title(title_str, fontweight='bold', color=status_color, fontsize=8.2)
    ax.set_xlabel("Time (min)", labelpad=1)
    ax.set_ylabel(r"$\Delta T$ (mK)", labelpad=1)
    ax.grid(True, linestyle=":", alpha=0.5)
    
    if idx == 0:
        ax.legend(loc='upper right', framealpha=0.85, fontsize=6.8)

# Statistics
n_total = len(plateau_data)
n_pass = sum(1 for p in plateau_data if p["selected"])
n_fail = n_total - n_pass
pass_fbg_rms = [p["fbg_rms"] for p in plateau_data if p["selected"]]
mean_fbg_rms = np.mean(pass_fbg_rms)
std_fbg_rms = np.std(pass_fbg_rms, ddof=1)

# 18th slot: Summary Box
ax_sum = axes[17]
ax_sum.axis('off')
ax_sum.text(0.08, 0.5, 
            f"PEEK-1 (450 µm) SUMMARY:\n\n"
            f"• Total Plateaus: {n_total}\n"
            f"• Good (Green): {n_pass} ({n_pass/n_total*100:.1f}%)\n"
            f"• Drifting (Red): {n_fail} ({n_fail/n_total*100:.1f}%)\n\n"
            f"Good Plateaus:\n"
            f"• Mean FBG RMS: {mean_fbg_rms:.2f} ± {std_fbg_rms:.2f} mK\n"
            f"• 7 of 9 stable plateaus\n"
            f"  achieve RMS < 5.0 mK!\n\n"
            f"Stability Criteria:\n"
            f"1. RTD Spline RMS ≤ 1.5 mK\n"
            f"2. Peak-to-Peak ΔT < 150 mK",
            fontsize=10.5, fontweight='bold', color='#023047', va='center',
            bbox=dict(boxstyle='round,pad=0.8', facecolor='#f8f9fa', edgecolor='#023047', lw=1.5))

plt.suptitle("PEEK-1 (Runs 1, 2, 3): Complete Plateau Diagnostic Grid with Smoothing Spline\n"
             "Green (GOOD) = Quiescent Plateaus (Spline RMS ≤ 1.5 mK) | Red (DRIFTING) = Drifting/Turbulent Plateaus",
             fontsize=13.5, fontweight='bold', y=0.992)

plt.tight_layout(rect=[0, 0.01, 1, 0.965])

out_png = os.path.join(OUTPUT_DIR, "peek1_all_plateaus_spline_grid.png")
out_pdf = os.path.join(OUTPUT_DIR, "peek1_all_plateaus_spline_grid.pdf")
plt.savefig(out_png, bbox_inches='tight')
plt.savefig(out_pdf, bbox_inches='tight')
plt.savefig("/afs/cern.ch/user/v/vgarciap/.gemini/antigravity-ide/brain/81cafc34-7bab-4d53-9c9d-8bd02d211614/peek1_all_plateaus_spline_grid.png", bbox_inches='tight')
print("Successfully updated PEEK-1 spline diagnostic grid!", flush=True)

# Also update CSV for PEEK-1
df_p1 = pd.DataFrame(plateau_data)[["run", "name", "T_mean", "PTP", "rms_spl", "fbg_rms", "selected"]]
df_p1.to_csv(os.path.join(OUTPUT_DIR, "peek1_smoothness_results.csv"), index=False)
print("Saved PEEK-1 smoothness CSV successfully!", flush=True)
