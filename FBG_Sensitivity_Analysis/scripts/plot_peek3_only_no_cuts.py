#!/usr/bin/env python3
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

OUTPUT_DIR = "/afs/cern.ch/user/v/vgarciap/rtd-calibration-ana/FBG_Sensitivity_Analysis/figures"
df = pd.read_csv(os.path.join(OUTPUT_DIR, "peek3_smoothness_results.csv"))

plt.rcParams.update({
    "font.size": 11,
    "font.family": "sans-serif",
    "axes.labelsize": 12,
    "axes.titlesize": 12.5,
    "xtick.labelsize": 10.5,
    "ytick.labelsize": 10.5,
    "legend.fontsize": 10.0
})

fig, ax1 = plt.subplots(1, 1, figsize=(9.2, 6.4), dpi=300)

run_colors = {
    "Run 1 (26/03/26)": "#9467bd",
    "Run 2 (27/03/26)": "#d62728",
    "Run 3 (20/04/26)": "#8c564b"
}

run_labels = {
    "Run 1 (26/03/26)": "Run 1 (26/03/26)",
    "Run 2 (27/03/26)": "Run 2 (27/03/26)",
    "Run 3 (20/04/26)": "Run 3 (20/04/26)"
}

for run_name, group in df.groupby("run"):
    c = run_colors.get(run_name, "#333333")
    lbl = run_labels.get(run_name, run_name)
    ax1.scatter(group["rms_spl"], group["fbg_rms"], marker='s', color=c, s=110, 
                edgecolor='black', lw=0.9, alpha=0.9, label=lbl, zorder=3)

# Offsets for collision-free plateau labels
label_offsets = {
    "P1_R1": (6, -10),
    "P2_R1": (6, 5),
    "P3_R1": (6, 5),
    "P4_R1": (6, -10),
    "P5_R1": (6, 5),
    "P6_R1": (6, 5),
    "P7_R1": (6, 5),
    "P1_R2": (-38, 6),
    "P2_R2": (-38, -12),
    "P3_R2": (-38, 6),
    "P4_R2": (6, 5),
    "P5_R2": (6, 5),
    "P6_R2": (-38, 6),
    "P7_R2": (-38, -12),
    "P1_R3": (6, 5),
    "P2_R3": (-38, 6),
    "P3_R3": (6, 5),
    "P4_R3": (6, -10)
}

for _, row in df.iterrows():
    p_name = row["name"]
    dx, dy = label_offsets.get(p_name, (6, 4))
    ax1.annotate(p_name, (row["rms_spl"], row["fbg_rms"]),
                 xytext=(dx, dy), textcoords="offset points", fontsize=8.5,
                 fontweight='bold', color='#1f2937')

# Objective reference lines
ax1.axvline(5.0, color='#023047', linestyle=':', lw=1.8, label=r'RTD Stability Limit ($\sigma \leq 5.0$ mK)', zorder=2)
ax1.axhline(5.0, color='#d90429', linestyle='--', lw=1.8, label=r'Target Resolution: 5.0 mK', zorder=2)

passed = df[df["selected"]]
mean_pass = passed["fbg_rms"].mean()
ax1.axhline(mean_pass, color='#2a9d8f', linestyle='-.', lw=2.0, 
            label=f'PEEK-3 Mean Tracking RMS: {df["fbg_rms"].mean():.1f} mK', zorder=2)

r1 = df["rms_spl"].corr(df["fbg_rms"])

ax1.set_xlabel('RTD Spline Residual RMS (mK)', fontweight='bold')
ax1.set_ylabel(r'Tracking Residual RMS: $\mathrm{RMS}(T_{\mathrm{FBG}} - T_{\mathrm{RTD}})$ (mK)', fontweight='bold')
ax1.set_title(f'PEEK-3 ($200\,\mu\mathrm{{m}}$, $S = 3.12\,\mathrm{{pm/K}}$): Tracking RMS vs. RTD Residual RMS (r = {r1:.2f})', fontweight='bold', pad=12)
ax1.set_xlim(0, 5.5)
ax1.set_ylim(2, 22)
ax1.grid(True, linestyle=":", alpha=0.6)
ax1.legend(loc='upper left', framealpha=0.9)

plt.tight_layout()
png_out = os.path.join(OUTPUT_DIR, "peek3_smoothness_no_cuts.png")
pdf_out = os.path.join(OUTPUT_DIR, "peek3_smoothness_no_cuts.pdf")
plt.savefig(png_out, bbox_inches='tight')
plt.savefig(pdf_out, bbox_inches='tight')
plt.savefig("/afs/cern.ch/user/v/vgarciap/.gemini/antigravity-ide/brain/81cafc34-7bab-4d53-9c9d-8bd02d211614/peek3_smoothness_no_cuts.png", bbox_inches='tight')
print(f"Generated clean PEEK-3 plot: r={r1:.2f}, Mean={mean_pass:.2f} mK", flush=True)
