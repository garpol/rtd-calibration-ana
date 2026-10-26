import os, numpy as np, pandas as pd, matplotlib.pyplot as plt
from matplotlib.lines import Line2D

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "..", "figures")
df = pd.read_csv(os.path.join(FIG, "peek4_smoothness_results.csv"))
df = df.rename(columns={"spl_rms": "rms_spl", "ptp": "PTP"})
SMOOTH_THR, PTP_THR = 1.5, 150.0
GREEN, RED = "#2b9348", "#d90429"
MARKERS = ['o', 's', '^', 'D', 'v']
runs = list(dict.fromkeys(df.run))
mk = {r: MARKERS[i % len(MARKERS)] for i, r in enumerate(runs)}
df['good'] = (df.rms_spl <= SMOOTH_THR) & (df.PTP < PTP_THR)

plt.rcParams.update({"font.size": 10.5, "font.family": "sans-serif", "axes.titlesize": 11.0,
                     "axes.labelsize": 10.5})

for s in (0, 1):
    c = f'fbg_rms_s{s}'
    sub = df[df[c].notna()]
    g = sub[sub.good][c]
    rv = sub.rms_spl.corr(sub[c])
    
    fig, ax = plt.subplots(figsize=(7.6, 5.8), dpi=250)
    YCAP = 60.0
    ytop = min(max(sub[c].max() * 1.15, 6.0), YCAP)
    for _, r in sub.iterrows():
        ax.scatter(r.rms_spl, r[c], marker=mk[r.run], s=95 if r.good else 75,
                   color=GREEN if r.good else RED, edgecolor='#004b23' if r.good else '#6a040f',
                   lw=1.0, alpha=0.95, zorder=4 if r.good else 3)
        ax.annotate(r['name'], (r.rms_spl, r[c]), xytext=(4, 3), textcoords='offset points',
                    fontsize=6.5, color='#1f2937')
    ax.axvline(SMOOTH_THR, color='#023047', ls=':', lw=2.0)
    ax.axhline(5.0, color='#6c757d', ls='--', lw=1.3)
    
    sens_lbl = "FBG-1, $\\lambda \\approx 1532$ nm" if s == 0 else "FBG-2, $\\lambda \\approx 1535$ nm"
    ax.set_title(f"PEEK-4 (450 µm) -- Sensor {s} ({sens_lbl})   (r = {rv:.2f})\n"
                 f"good: {len(g)}/{len(sub)} | <RMS>good = {g.mean():.2f} ± {g.std():.2f} mK | "
                 f"median all = {sub[c].median():.2f} mK", fontweight='bold', fontsize=10.5)
    ax.set_xlabel('RTD spline residual RMS (mK)', fontweight='bold')
    ax.set_ylabel(r'Tracking RMS(T$_{\mathrm{FBG}}$ − T$_{\mathrm{RTD}}$) (mK)', fontweight='bold')
    ax.set_xlim(0, max(sub.rms_spl.max() * 1.15, 2.0))
    ax.set_ylim(0, ytop)
    ax.grid(True, ls=':', alpha=0.6)
    
    leg = [Line2D([0], [0], marker='s', color='w', markerfacecolor=GREEN, markersize=9,
                  label=rf'Good ($\sigma_{{spl}}\leq${SMOOTH_THR} mK, PTP<{PTP_THR:.0f} mK)'),
           Line2D([0], [0], marker='s', color='w', markerfacecolor=RED, markersize=9, label='Drifting'),
           Line2D([0], [0], color='#023047', ls=':', lw=2, label=f'{SMOOTH_THR} mK'),
           Line2D([0], [0], color='#6c757d', ls='--', lw=1.3, label='5 mK target')] + \
          [Line2D([0], [0], marker=mk[r], color='w', markerfacecolor='#555', markersize=8, label=r) for r in runs]
    leg_obj = fig.legend(handles=leg, loc='lower center', ncol=4, fontsize=8.0, bbox_to_anchor=(0.5, 0.025))
    fig.tight_layout(rect=[0, 0.19, 1, 0.96])
    for ext in ('png', 'pdf'):
        fig.savefig(os.path.join(FIG, f"unified_peek4_sensor{s}_summary.{ext}"), bbox_inches='tight', pad_inches=0.25, bbox_extra_artists=[leg_obj])
    plt.close(fig)
    print(f"Saved figures/unified_peek4_sensor{s}_summary")
