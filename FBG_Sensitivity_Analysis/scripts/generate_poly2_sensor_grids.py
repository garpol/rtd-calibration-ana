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
os.makedirs(OUTPUT_DIR, exist_ok=True)

CONFIG = [
    {
        'run_id': 'Run 1 (30/04/26)',
        'file': '/eos/user/j/jcapotor/FBGdata/ROOTFiles/pressure_setup/20260430.root',
        'date': (2026, 4, 30),
        'shift': 14280.0,
        'rtd_idx': 7,
        'sens_s0': 3.64,
        'sens_s1': 3.62,
        'lag': 0.0,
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
        'sens_s0': 3.585,
        'sens_s1': 3.614,
        'lag': 0.0,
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
        'sens_s0': 3.685,
        'sens_s1': 3.696,
        'lag': 0.0,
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

print("Processing ROOT files for Sensor 0 and Sensor 1...", flush=True)

runs_data = []
for run in CONFIG:
    with uproot.open(run['file']) as f:
        peak_data = f['peak'].arrays(['t', 'wav'], library='np')
        temp_data = f['temp'].arrays(['t', 'temp'], library='np')

    t_temp = np.asarray(temp_data['t'], dtype=float).reshape(-1)
    t_peak = np.asarray(peak_data['t'][:, 0], dtype=float) + run['shift']
    temp_ref = np.asarray(temp_data['temp'][:, run['rtd_idx']], dtype=float)
    
    # Both polarizations mean for Sensor 0 and Sensor 1
    w_s0 = (peak_data['wav'][:, 0, 0] * 1e9 + peak_data['wav'][:, 1, 0] * 1e9) / 2.0
    w_s1 = (peak_data['wav'][:, 0, 1] * 1e9 + peak_data['wav'][:, 1, 1] * 1e9) / 2.0
    
    good = (w_s0 > 1500) & (w_s1 > 1500) & np.isfinite(w_s0) & np.isfinite(w_s1)
    t_peak_g, w_s0_g, w_s1_g = t_peak[good], w_s0[good], w_s1[good]

    dt_fbg = np.median(np.diff(t_peak_g))
    n_win = max(1, int(round(1.0 / dt_fbg)))
    
    fbg_mK_s0 = (w_s0_g - np.mean(w_s0_g)) * 1000.0 / (run['sens_s0'] / 1000.0)
    fbg_mK_s1 = (w_s1_g - np.mean(w_s1_g)) * 1000.0 / (run['sens_s1'] / 1000.0)
    
    y, m, d = run['date']

    run_plateaus = []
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

        # Spline fit of RTD
        n_knots = max(1, int(round((t_min[-1] - t_min[0]) / 2.5)))
        knots = np.linspace(t_min[1], t_min[-2], n_knots + 2)[1:-1]
        tck = splrep(t_min, T_mK, k=3, t=knots)
        spl_fit = splev(t_min, tck)
        res_spl = T_mK - spl_fit
        rms_spl = np.std(res_spl)

        is_selected = (rms_spl <= 1.5) and (np.ptp(T_mK) < 150.0)

        # FBG S0
        mW0 = (t_peak_g >= t0 - 120.0) & (t_peak_g <= tf + 120.0)
        tW0 = t_peak_g[mW0]
        fbg_sub0 = pd.Series(fbg_mK_s0[mW0]).rolling(n_win, center=True, min_periods=1).mean().values
        fbg_at_rtd0 = np.interp(tT, tW0 - run['lag'], fbg_sub0)
        fbg_rel0 = fbg_at_rtd0 - np.mean(fbg_at_rtd0)
        fbg_rms0 = np.sqrt(np.mean((fbg_rel0 - T_mK)**2))

        # FBG S1
        fbg_sub1 = pd.Series(fbg_mK_s1[mW0]).rolling(n_win, center=True, min_periods=1).mean().values
        fbg_at_rtd1 = np.interp(tT, tW0 - run['lag'], fbg_sub1)
        fbg_rel1 = fbg_at_rtd1 - np.mean(fbg_at_rtd1)
        fbg_rms1 = np.sqrt(np.mean((fbg_rel1 - T_mK)**2))

        run_plateaus.append({
            "run": run["run_id"],
            "name": name,
            "T_mean": np.mean(T_raw),
            "PTP": np.ptp(T_mK),
            "t_min": t_min,
            "T_mK": T_mK,
            "spl_fit": spl_fit,
            "rms_spl": rms_spl,
            "selected": is_selected,
            "fbg_rel_s0": fbg_rel0,
            "fbg_rms_s0": fbg_rms0,
            "fbg_rel_s1": fbg_rel1,
            "fbg_rms_s1": fbg_rms1
        })
    runs_data.extend(run_plateaus)

print(f"Total plateaus loaded: {len(runs_data)}", flush=True)

plt.rcParams.update({
    "font.size": 8.0,
    "font.family": "sans-serif",
    "axes.labelsize": 8.0,
    "axes.titlesize": 8.5,
    "xtick.labelsize": 7.0,
    "ytick.labelsize": 7.0
})

def make_grid(sensor_idx, sensor_name, wav_label, sens_label):
    fig, axes = plt.subplots(4, 6, figsize=(22, 13), dpi=300)
    axes = axes.flatten()

    fbg_rel_key = f"fbg_rel_s{sensor_idx}"
    fbg_rms_key = f"fbg_rms_s{sensor_idx}"

    for idx, p in enumerate(runs_data):
        ax = axes[idx]
        
        # Check if this plateau is excluded for Sensor 0
        is_s0_run1 = (sensor_idx == 0) and ("Run 1" in p["run"])

        ax.plot(p["t_min"], p["T_mK"], 'o', color='#2b2d42', markersize=2.0, alpha=0.6, label='RTD Raw')
        ax.plot(p["t_min"], p["spl_fit"], color='#2a9d8f', lw=1.7, label='Spline Fit')
        
        if is_s0_run1:
            # Excluded state for Sensor 0 in Run 1
            status_text = "EXCLUDED"
            status_color = "#64748b"
            box_bg = "#f1f5f9"
            ax.set_facecolor(box_bg)
            for spine in ax.spines.values():
                spine.set_edgecolor(status_color)
                spine.set_linewidth(1.4)
                spine.set_linestyle('--')
            
            # Overlay note explaining exclusion
            ax.text(0.5, 0.5, "EXCLUDED\nHardware acquisition failure\n(Channel S0, Run 1)",
                    transform=ax.transAxes, ha='center', va='center',
                    fontsize=7.8, fontweight='bold', color='#475569',
                    bbox=dict(boxstyle='round,pad=0.4', facecolor='#e2e8f0', edgecolor='#94a3b8', alpha=0.9))
            
            title_str = f"{p['name']} ({p['T_mean']:.1f} K) - EXCLUDED\nSpline RMS: {p['rms_spl']:.2f} mK | FBG S0 Excluded"
            ax.set_title(title_str, fontweight='bold', pad=4, color='#334155')
        else:
            fbg_color = '#e76f51' if sensor_idx == 1 else '#1d3557'
            ax.plot(p["t_min"], p[fbg_rel_key], color=fbg_color, lw=1.3, linestyle='--', alpha=0.85, label=f'FBG {sensor_name}')
            
            status_text = "GOOD" if p["selected"] else "DRIFTING"
            status_color = "#2a9d8f" if p["selected"] else "#d90429"
            box_bg = "#e8f5e9" if p["selected"] else "#ffebee"
            
            ax.set_facecolor(box_bg)
            for spine in ax.spines.values():
                spine.set_edgecolor(status_color)
                spine.set_linewidth(1.7)
                
            title_str = f"{p['name']} ({p['T_mean']:.1f} K) - {status_text}\nSpline RMS: {p['rms_spl']:.2f} mK | FBG RMS: {p[fbg_rms_key]:.2f} mK"
            ax.set_title(title_str, fontweight='bold', pad=4)

        ax.set_xlabel("Time (min)", labelpad=2)
        ax.set_ylabel("ΔT (mK)", labelpad=2)
        ax.grid(True, linestyle=":", alpha=0.5)
        if idx == 0:
            ax.legend(loc='upper right', fontsize=6.5, framealpha=0.8)

    # 24th panel: Summary Box
    summary_ax = axes[-1]
    summary_ax.axis('off')

    passed_p = [p for p in runs_data if p["selected"]]
    n_total = len(runs_data)

    if sensor_idx == 0:
        eval_p = [p for p in runs_data if "Run 1" not in p["run"]]
        eval_passed = [p for p in eval_p if p["selected"]]
        n_eval = len(eval_p)
        n_eval_pass = len(eval_passed)
        n_eval_fail = n_eval - n_eval_pass
        
        mean_rms = np.mean([p[fbg_rms_key] for p in eval_passed])
        std_rms = np.std([p[fbg_rms_key] for p in eval_passed], ddof=1)

        summary_text = (
            f"POLY-2 (Polyimide 200 µm)\n"
            f"Diagnostic Summary - {sensor_name}\n"
            f"------------------------------------\n"
            f"• Wavelength: {wav_label} | {sens_label}\n"
            f"• Total Plateaus: {n_total}\n"
            f"• Run 1 (P1-P9): 9 EXCLUDED (Gray)\n"
            f"  (Hardware acquisition failure in Channel S0)\n\n"
            f"Evaluated Plateaus (Runs 2 & 3):\n"
            f"• Evaluated: {n_eval}\n"
            f"• Good (Green): {n_eval_pass} ({n_eval_pass/n_eval*100:.1f}%)\n"
            f"• Drifting (Red): {n_eval_fail} ({n_eval_fail/n_eval*100:.1f}%)\n\n"
            f"Tracking Quality (Runs 2 & 3 Good):\n"
            f"• Mean FBG RMS: {mean_rms:.2f} ± {std_rms:.2f} mK\n\n"
            f"Stability Criteria:\n"
            f"1. RTD Spline RMS ≤ 1.5 mK\n"
            f"2. Peak-to-Peak ΔT < 150 mK"
        )
        subtitle = (
            f"POLY-2 ({sensor_name}, {wav_label}): Complete Plateau Diagnostic Grid with Smoothing Spline\n"
            f"Green (GOOD) = Quiescent Plateaus (Spline RMS ≤ 1.5 mK) | Red (DRIFTING) = Drifting/Turbulent | Gray = Excluded Run 1 (Hardware failure S0)"
        )
    else:
        n_pass = len(passed_p)
        n_fail = n_total - n_pass
        mean_rms = np.mean([p[fbg_rms_key] for p in passed_p])
        std_rms = np.std([p[fbg_rms_key] for p in passed_p], ddof=1)

        summary_text = (
            f"POLY-2 (Polyimide 200 µm)\n"
            f"Diagnostic Summary - {sensor_name}\n"
            f"------------------------------------\n"
            f"• Wavelength: {wav_label} | {sens_label}\n"
            f"• Total Plateaus: {n_total}\n"
            f"• Good (Green): {n_pass} ({n_pass/n_total*100:.1f}%)\n"
            f"• Drifting (Red): {n_fail} ({n_fail/n_total*100:.1f}%)\n\n"
            f"Tracking Quality (All Good Plateaus):\n"
            f"• Mean FBG RMS: {mean_rms:.2f} ± {std_rms:.2f} mK\n\n"
            f"Stability Criteria:\n"
            f"1. RTD Spline RMS ≤ 1.5 mK\n"
            f"2. Peak-to-Peak ΔT < 150 mK"
        )
        subtitle = (
            f"POLY-2 ({sensor_name}, {wav_label}): Complete Plateau Diagnostic Grid with Smoothing Spline\n"
            f"Green (GOOD) = Quiescent Plateaus (Spline RMS ≤ 1.5 mK) | Red (DRIFTING) = Drifting/Turbulent Plateaus"
        )

    summary_ax.text(
        0.5, 0.5, summary_text,
        fontsize=9.2, fontweight='bold', color='#023047', va='center', ha='center',
        bbox=dict(boxstyle='round,pad=0.8', facecolor='#f8f9fa', edgecolor='#023047', lw=1.5)
    )

    plt.suptitle(subtitle, fontsize=12.5, fontweight='bold', y=0.992)
    plt.tight_layout(rect=[0, 0.01, 1, 0.965])

    file_prefix = f"poly2_sensor{sensor_idx}_splines_diagnostic_grid"
    out_png = os.path.join(OUTPUT_DIR, f"{file_prefix}.png")
    out_pdf = os.path.join(OUTPUT_DIR, f"{file_prefix}.pdf")
    plt.savefig(out_png, bbox_inches='tight')
    plt.savefig(out_pdf, bbox_inches='tight')
    plt.close()
    print(f"Generated {file_prefix} (PNG + PDF)", flush=True)

# Generate Sensor 0 with Run 1 marked as EXCLUDED
make_grid(0, "Sensor 0", "1544.0 nm", "S ≈ 3.64 pm/K")

# Generate Sensor 1 with all runs
make_grid(1, "Sensor 1", "1563.5 nm", "S ≈ 3.65 pm/K")

# Copy Sensor 1 to default poly2_splines_diagnostic_grid
import shutil
shutil.copy(os.path.join(OUTPUT_DIR, "poly2_sensor1_splines_diagnostic_grid.pdf"),
            os.path.join(OUTPUT_DIR, "poly2_splines_diagnostic_grid.pdf"))
shutil.copy(os.path.join(OUTPUT_DIR, "poly2_sensor1_splines_diagnostic_grid.png"),
            os.path.join(OUTPUT_DIR, "poly2_splines_diagnostic_grid.png"))

print("Successfully generated all POLY-2 sensor diagnostic grids!", flush=True)
