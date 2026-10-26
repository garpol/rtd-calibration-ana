#!/usr/bin/env python3
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

FIG = '/afs/cern.ch/user/v/vgarciap/rtd-calibration-ana/FBG_Sensitivity_Analysis/figures'
SMOOTH_THR, PTP_THR = 1.5, 150.0
GREEN, RED = '#2b9348', '#d90429'

df_comp = pd.read_csv(os.path.join(FIG, 'unified_fiber_comparison.csv'))
df_comp = df_comp.sort_values(by='fbg_rms_good_mean', ascending=True)

def load_all_points():
    fibers = ['PEEK-4', 'PEEK-1', 'PEEK-3', 'PEEK-7', 'POLY-2', 'DW-3', 'FBGS-2']
    all_data = {}
    for f in fibers:
        if f == 'PEEK-4':
            d = pd.read_csv(os.path.join(FIG, 'peek4_smoothness_results.csv'))
            d = d.rename(columns={'spl_rms': 'rms_spl', 'ptp': 'PTP'})
            all_data['PEEK-4'] = (d, ['fbg_rms_s0', 'fbg_rms_s1'])
        else:
            fname = {'PEEK-1': 'peek1', 'PEEK-3': 'peek3', 'PEEK-7': 'peek7',
                     'POLY-2': 'poly2', 'DW-3': 'dw3', 'FBGS-2': 'fbgs2'}[f]
            d = pd.read_csv(os.path.join(FIG, f'{fname}_smoothness_results.csv'))
            if 'fbg_rms' in d.columns:
                d = d.rename(columns={'fbg_rms': 'fbg_rms_s0'})
            if f == 'POLY-2':
                d.loc[d['run'].str.contains('Run 1', na=False), 'fbg_rms_s0'] = np.nan
            cols = [c for c in d.columns if c.startswith('fbg_rms_s') and d[c].notna().any()]
            all_data[f] = (d, cols)
    return all_data

data = load_all_points()

# Filter df_comp: take PEEK-7 once to represent S1-S3 (identical data)
plot_rows = []
peek7_added = False
for _, r in df_comp.iterrows():
    if r['fiber'] == 'PEEK-7':
        if not peek7_added:
            plot_rows.append(r)
            peek7_added = True
    else:
        plot_rows.append(r)
df_plot = pd.DataFrame(plot_rows)

fig, ax = plt.subplots(figsize=(12.5, 6.2), dpi=250)
rng = np.random.default_rng(42)

x_labels = []
for idx, (_, row) in enumerate(df_plot.iterrows()):
    f = row['fiber']
    s = int(row['sensor'])
    d, cols = data[f]
    col = f'fbg_rms_s{s}'
    sub = d[d[col].notna()].copy()
    good = (sub.rms_spl <= SMOOTH_THR) & (sub.PTP < PTP_THR)
    
    vals = sub[col].values
    good_vals = vals[good]
    bad_vals = vals[~good]
    
    xj_good = idx + rng.uniform(-0.16, 0.16, len(good_vals))
    xj_bad = idx + rng.uniform(-0.16, 0.16, len(bad_vals))
    
    ax.scatter(xj_good, good_vals, color=GREEN, edgecolor='#004b23', s=42, zorder=4,
               label=r'Quiescent plateaus ($\sigma_\mathrm{spl} \leq 1.5$ mK)' if idx == 0 else '')
    ax.scatter(xj_bad, bad_vals, color=RED, marker='x', alpha=0.65, lw=1.3, s=36, zorder=3,
               label=r'Drifting / Turbulent plateaus' if idx == 0 else '')
    
    if len(good_vals) > 0:
        m, s_val = row['fbg_rms_good_mean'], row['fbg_rms_good_std']
        yerr_low = min(s_val, m - 1.05) if m > 1.05 else 0.1
        ax.errorbar(idx, m, yerr=[[yerr_low], [s_val]], fmt='o', color='#023047',
                    ecolor='#023047', elinewidth=2.2, capsize=4, capthick=1.8, markersize=5.5, zorder=5)
        txt = f'{len(good_vals)}/{len(vals)}' + chr(10) + f'{m:.1f} mK'
        ax.text(idx, 1.01, txt,
                ha='center', va='bottom', fontsize=8, fontweight='bold', transform=ax.get_xaxis_transform())

    if f == 'PEEK-7':
        sensor_str = f'{f}' + chr(10) + 'S1–S3†'
    elif f == 'POLY-2' and s == 0:
        sensor_str = f'{f}' + chr(10) + f'S{s}*'
    elif f == 'FBGS-2' and s in (0, 2):
        sensor_str = f'{f}' + chr(10) + f'S{s}‡'
    elif f == 'PEEK-4' and s == 1:
        sensor_str = f'{f}' + chr(10) + f'S{s}§'
    elif f == 'DW-3' and s == 4:
        sensor_str = f'{f}' + chr(10) + r'S{s}$^\parallel$'
    else:
        sensor_str = f'{f}' + chr(10) + f'S{s}'
    x_labels.append(sensor_str)

ax.axhline(5.0, color='#2a9d8f', ls='--', lw=1.8, label=r'5 mK reference benchmark', zorder=2)
ax.axhline(20.0, color='#e76f51', ls='-.', lw=2.0, label=r'20 mK target gradient resolution ($\Delta T$)', zorder=2)

ax.set_yscale('log')
ax.set_ylim(1.0, 150.0)
ax.set_xticks(range(len(df_plot)))
ax.set_xticklabels(x_labels, fontsize=8.5)
ax.set_ylabel(r'Tracking $\mathrm{RMS}(T_\mathrm{FBG} - T_\mathrm{RTD})$ per plateau (mK)', fontweight='bold', fontsize=10.5)
ax.set_title('FBG Tracking Resolution across All Fibers and Sensors vs 20 mK Gradient Target' + chr(10) + 'Solid navy points: ' + r'$\langle\mathrm{RMS}\rangle_\mathrm{good} \pm 1\sigma$' + ' | Green circles: quiescent plateaus | Red crosses: turbulent plateaus', fontweight='bold', fontsize=10.5, pad=38)
ax.grid(True, axis='y', ls=':', alpha=0.6)
ax.legend(loc='upper left', framealpha=0.92, fontsize=8.2)

fig.text(0.03, -0.02, r'* POLY-2 S0: R1 excluded (hardware failure). | † PEEK-7: S1–S3 identical data (17.5 mK; residual dominated by RTD variation, RMS ≈ PTP/√12; under study). | ‡ FBGS-2: Averages driven by jumps. | § PEEK-4 S1: good plateaus: Run 1 16–19 mK, Run 2 1.3 & 19.3 mK, Run 3 3.3–6.4 mK (calibration/alignment under study). | $^\parallel$ DW-3 S4: 14 plateaus (R1 not measured).',
         fontsize=7.3, fontstyle='italic', color='#495057')

fig.tight_layout()
fig.savefig(os.path.join(FIG, 'unified_fbg_tracking_resolution.png'), bbox_inches='tight')
fig.savefig(os.path.join(FIG, 'unified_fbg_tracking_resolution.pdf'), bbox_inches='tight')
plt.close(fig)
print('SUCCESS! Generated unified_fbg_tracking_resolution.pdf')
