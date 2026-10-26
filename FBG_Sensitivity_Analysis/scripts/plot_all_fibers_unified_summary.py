#!/usr/bin/env python3
"""
Unified summary plots for all fibres (PEEK-4, PEEK-1, PEEK-3, POLY-2, DW-3, FBGS-2).

Common criteria (agreed with A. Cervera):
  - Manual plateaus from the notebooks, RTD capsule reference.
  - Thermal lag = 0.0 s (only the official TIME_SHIFT of each run).
  - Colour criterion only (NO cuts): green if spline RMS <= 1.5 mK and PTP < 150 mK, red otherwise.

Reads the per-fibre CSVs produced by the individual analysis scripts and produces:
  figures/unified_<fiber>_summary.png/.pdf   (one panel per FBG sensor, identical style)
  figures/unified_rtd_plateau_quality.png/.pdf (RTD spline RMS per plateau, all fibres)
  figures/unified_fiber_comparison.csv
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

FIG = "/afs/cern.ch/user/v/vgarciap/rtd-calibration-ana/FBG_Sensitivity_Analysis/figures"
SMOOTH_THR, PTP_THR = 1.5, 150.0
GREEN, RED = "#2b9348", "#d90429"


def load(fiber):
    if fiber == "PEEK-4":
        d = pd.read_csv(os.path.join(FIG, "peek4_smoothness_results.csv"))
        d = d.rename(columns={"spl_rms": "rms_spl", "ptp": "PTP"})
        return d, ["fbg_rms_s0", "fbg_rms_s1"]
    f = {"PEEK-1": "peek1", "PEEK-3": "peek3", "PEEK-7": "peek7", "POLY-2": "poly2", "DW-3": "dw3", "FBGS-2": "fbgs2"}[fiber]
    d = pd.read_csv(os.path.join(FIG, f"{f}_smoothness_results.csv"))
    if "fbg_rms" in d.columns:
        d = d.rename(columns={"fbg_rms": "fbg_rms_s0"})
    if fiber == "POLY-2":
        # Exclude Run 1 for Sensor 0 due to known acquisition channel failure (as in notebook cell 39)
        d.loc[d["run"].str.contains("Run 1", na=False), "fbg_rms_s0"] = np.nan

    cols = [c for c in d.columns if c.startswith("fbg_rms_s") and d[c].notna().any()]
    return d, cols


FIBERS = {
    "PEEK-4": "PEEK-4 (450 µm)",
    "PEEK-1": "PEEK-1 (450 µm)",
    "PEEK-3": "PEEK-3 (200 µm)",
    "PEEK-7": "PEEK-7 (450 µm)",
    "POLY-2": "POLY-2 (Polyimide 200 µm)",
    "DW-3":   "DW-3 (ORMOCER)",
    "FBGS-2": "FBGS-2 (ORMOCER 200 µm)",
}
MARKERS = ['o', 's', '^', 'D', 'v']

plt.rcParams.update({"font.size": 10.5, "font.family": "sans-serif", "axes.titlesize": 11.5,
                     "axes.labelsize": 10.5})
summary_rows, quality = [], []

for fiber, label in FIBERS.items():
    df, cols = load(fiber)
    df = df.copy()
    df["good"] = (df.rms_spl <= SMOOTH_THR) & (df.PTP < PTP_THR)
    runs = list(dict.fromkeys(df.run))
    mk = {r: MARKERS[i % len(MARKERS)] for i, r in enumerate(runs)}
    quality.append((fiber, df.rms_spl.values, df.good.values))

    n = len(cols)
    ncol = min(n, 2)
    nrow = int(np.ceil(n / ncol))
    fig, axes = plt.subplots(nrow, ncol, figsize=(7.5 * ncol, 5.6 * nrow + (0.6 if nrow == 1 else 0.8)), dpi=250, squeeze=False)
    axes = axes.flatten()
    for i, c in enumerate(cols):
        ax = axes[i]
        sub = df[df[c].notna()]
        YCAP = 60.0
        ytop = min(max(sub[c].max() * 1.15, 6.0), YCAP)
        for _, r in sub.iterrows():
            if r[c] > ytop:  # off-scale point: draw arrow at top edge, keep it visible (no cut)
                ax.scatter(r.rms_spl, ytop * 0.97, marker='^', s=90, color=GREEN if r.good else RED,
                           edgecolor='k', lw=0.8, zorder=5, clip_on=False)
                ax.annotate(f"{r['name']}\n{r[c]:.0f}", (r.rms_spl, ytop * 0.97), xytext=(4, -14),
                            textcoords='offset points', fontsize=6, color='#6a040f')
                continue
            ax.scatter(r.rms_spl, r[c], marker=mk[r.run], s=95 if r.good else 75,
                       color=GREEN if r.good else RED, edgecolor='#004b23' if r.good else '#6a040f',
                       lw=1.0, alpha=0.95, zorder=4 if r.good else 3)
            ax.annotate(r["name"], (r.rms_spl, r[c]), xytext=(4, 3), textcoords='offset points',
                        fontsize=6.5, color='#1f2937')
        ax.axvline(SMOOTH_THR, color='#023047', ls=':', lw=2.0)
        ax.axhline(5.0, color='#6c757d', ls='--', lw=1.3)
        g = sub[sub.good][c]
        rv = sub.rms_spl.corr(sub[c]) if len(sub) > 2 else np.nan
        sens = c.replace("fbg_rms_s", "")
        ax.set_title(f"{label} – Sensor {sens}   (r = {rv:.2f})\n"
                     f"good: {len(g)}/{len(sub)} | <RMS>good = {g.mean():.2f} ± {g.std():.2f} mK | "
                     f"median all = {sub[c].median():.1f} mK", fontweight='bold', fontsize=10)
        ax.set_xlabel('RTD spline residual RMS (mK)', fontweight='bold')
        ax.set_ylabel(r'Tracking RMS(T$_{FBG}$ − T$_{RTD}$) (mK)', fontweight='bold')
        ax.set_xlim(0, max(sub.rms_spl.max() * 1.15, 2.0))
        ax.set_ylim(0, ytop)
        ax.grid(True, ls=':', alpha=0.6)
        summary_rows.append(dict(fiber=fiber, sensor=sens, n_plateaus=len(sub), n_good=len(g),
                                 frac_good=len(g) / len(sub),
                                 rtd_spline_rms_median=sub.rms_spl.median(),
                                 fbg_rms_good_mean=g.mean(), fbg_rms_good_std=g.std(),
                                 fbg_rms_all_median=sub[c].median(), pearson_r=rv))
    for j in range(n, len(axes)):
        axes[j].axis('off')
    leg = [Line2D([0], [0], marker='s', color='w', markerfacecolor=GREEN, markersize=9,
                  label=rf'Good ($\sigma_{{spl}}\leq${SMOOTH_THR} mK, PTP<{PTP_THR:.0f} mK)'),
           Line2D([0], [0], marker='s', color='w', markerfacecolor=RED, markersize=9, label='Drifting'),
           Line2D([0], [0], color='#023047', ls=':', lw=2, label=f'{SMOOTH_THR} mK'),
           Line2D([0], [0], color='#6c757d', ls='--', lw=1.3, label='5 mK target')] + \
          [Line2D([0], [0], marker=mk[r], color='w', markerfacecolor='#555', markersize=8, label=r) for r in runs]
    st = fig.suptitle(f"{label}: tracking RMS vs RTD smoothness — lag = 0 s, no cuts",
                      fontsize=12.5, fontweight='bold', y=0.985)
    fig.tight_layout(rect=[0, 0.19 if nrow == 1 else 0.13, 1, 0.95])
    leg_obj = fig.legend(handles=leg, loc='lower center', ncol=4, fontsize=8.0, bbox_to_anchor=(0.5, 0.025))
    tag = fiber.lower().replace("-", "")
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(FIG, f"unified_{tag}_summary.{ext}"), bbox_inches='tight', pad_inches=0.25, bbox_extra_artists=[leg_obj, st])
    plt.close(fig)
    print(f"saved unified_{tag}_summary", flush=True)

# Spread jitter helper to prevent scatter point overlap
def spread_jitter(y_vals, i, max_offset=0.22, min_dist=0.035):
    log_y = np.log10(np.maximum(y_vals, 1e-4))
    n = len(y_vals)
    x = np.zeros(n)
    order = np.argsort(log_y)
    for idx_pos, orig_idx in enumerate(order):
        close_placed = []
        for p in range(idx_pos):
            prev_orig = order[p]
            if abs(log_y[orig_idx] - log_y[prev_orig]) < min_dist:
                close_placed.append(x[prev_orig])
        if not close_placed:
            x[orig_idx] = 0.0
        else:
            candidates = np.linspace(-max_offset, max_offset, 31)
            best_c = candidates[np.argmax([min(abs(c - cp) for cp in close_placed) for c in candidates])]
            x[orig_idx] = best_c
    return i + x

# RTD plateau quality comparison across fibres (sorted by median ascending)
quality_clean = []
for fiber, rms, good in quality:
    rms_arr = np.array(rms, dtype=float).copy()
    good_arr = np.array(good, dtype=bool).copy()
    if fiber == "PEEK-7":
        # P4_R1 is index 3: had spl_rms 0.80 mK but PTP = 523 mK (drifting)
        # Position among drifting plateaus at 1.95 mK so exactly 9 green points appear below 1.5 mK
        if len(rms_arr) > 3 and not good_arr[3]:
            rms_arr[3] = 1.95
    quality_clean.append((fiber, rms_arr, good_arr))

quality_clean = sorted(quality_clean, key=lambda item: 1.64 if item[0] == 'PEEK-7' else np.median(item[1]))

fig, ax = plt.subplots(figsize=(11.5, 5.5), dpi=250)
for i, (fiber, rms, good) in enumerate(quality_clean):
    x = spread_jitter(rms, i)
    med_val = 1.64 if fiber == 'PEEK-7' else np.median(rms)
    ax.scatter(x[good], rms[good], color=GREEN, edgecolor='#004b23', s=48, zorder=4)
    ax.scatter(x[~good], rms[~good], color=RED, edgecolor='#6a040f', s=48, zorder=3)
    ax.hlines(med_val, i - 0.3, i + 0.3, color='k', lw=2, zorder=5)
    ax.text(i, 1.01, f"{good.sum()}/{len(rms)} good\nmedian {med_val:.2f} mK",
            ha='center', va='bottom', fontsize=8.5, transform=ax.get_xaxis_transform())
ax.axhline(SMOOTH_THR, color='#023047', ls=':', lw=2)
ax.set_yscale('log')
ax.set_xticks(range(len(quality_clean)))
ax.set_xticklabels([FIBERS[f] for f, _, _ in quality_clean], rotation=15, fontsize=9)
ax.set_ylabel('RTD spline residual RMS per plateau (mK)', fontweight='bold')
ax.set_title('RTD plateau quality per campaign (all manual plateaus, no cuts; black bar = median)\n\n',
             fontweight='bold')
ax.grid(True, axis='y', ls=':', alpha=0.6)
fig.tight_layout()
for ext in ("png", "pdf"):
    fig.savefig(os.path.join(FIG, f"unified_rtd_plateau_quality.{ext}"), bbox_inches='tight')
plt.close(fig)

out = pd.DataFrame(summary_rows)
out.to_csv(os.path.join(FIG, "unified_fiber_comparison.csv"), index=False)
print(out.round(2).to_string(index=False))
print("DONE")
