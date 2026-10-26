#!/usr/bin/env python3
import os
import datetime
import uproot
import numpy as np
import pandas as pd
from scipy.interpolate import splrep, splev

OUTPUT_DIR = "/afs/cern.ch/user/v/vgarciap/rtd-calibration-ana/FBG_Sensitivity_Analysis/figures"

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

rows = []

for run in CONFIG:
    print(f"Processing {run['run_id']}...", flush=True)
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
    t_peak, w_s0, w_s1 = t_peak[good], w_s0[good], w_s1[good]

    dt_fbg = np.median(np.diff(t_peak))
    n_win = max(1, int(round(1.0 / dt_fbg)))
    fbg_mK_s0 = (w_s0 - np.mean(w_s0)) * 1000.0 / (run['sens_s0'] / 1000.0)
    fbg_mK_s1 = (w_s1 - np.mean(w_s1)) * 1000.0 / (run['sens_s1'] / 1000.0)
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
        
        # Sensor 0 tracking
        fbg_sub0 = pd.Series(fbg_mK_s0[mW]).rolling(n_win, center=True, min_periods=1).mean().values
        fbg_at_rtd0 = np.interp(tT, tW - run['lag'], fbg_sub0)
        fbg_rel0 = fbg_at_rtd0 - np.mean(fbg_at_rtd0)
        fbg_rms0 = np.sqrt(np.mean((fbg_rel0 - T_mK)**2))

        # Sensor 1 tracking
        fbg_sub1 = pd.Series(fbg_mK_s1[mW]).rolling(n_win, center=True, min_periods=1).mean().values
        fbg_at_rtd1 = np.interp(tT, tW - run['lag'], fbg_sub1)
        fbg_rel1 = fbg_at_rtd1 - np.mean(fbg_at_rtd1)
        fbg_rms1 = np.sqrt(np.mean((fbg_rel1 - T_mK)**2))

        # Spline fit
        n_knots = max(1, int(round((t_min[-1] - t_min[0]) / 2.5)))
        knots = np.linspace(t_min[1], t_min[-2], n_knots + 2)[1:-1]
        tck = splrep(t_min, T_mK, k=3, t=knots)
        spl_fit = splev(t_min, tck)
        res_spl = T_mK - spl_fit
        rms_spl = np.std(res_spl)

        rows.append({
            'run': run['run_id'],
            'name': name,
            'T_mean': np.mean(T_raw),
            'PTP': np.ptp(T_mK),
            'Duration_min': t_min[-1] - t_min[0],
            'rms_spl': rms_spl,
            'fbg_rms_s0': fbg_rms0,
            'fbg_rms_s1': fbg_rms1,
            'selected': (rms_spl <= 1.5) and (np.ptp(T_mK) < 150.0)
        })

df_poly = pd.DataFrame(rows)
df_poly.to_csv(os.path.join(OUTPUT_DIR, "poly2_smoothness_results.csv"), index=False)
print("Saved poly2_smoothness_results.csv successfully!", flush=True)

pass_df = df_poly[df_poly['selected']]
print(f"Total plateaus: {len(df_poly)}, Passed: {len(pass_df)}")
print(f"Sensor 0 Passed Mean RMS: {pass_df['fbg_rms_s0'].mean():.2f} ± {pass_df['fbg_rms_s0'].std():.2f} mK")
print(f"Sensor 1 Passed Mean RMS: {pass_df['fbg_rms_s1'].mean():.2f} ± {pass_df['fbg_rms_s1'].std():.2f} mK")
