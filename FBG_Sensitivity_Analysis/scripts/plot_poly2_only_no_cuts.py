#!/usr/bin/env python3
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

OUTPUT_DIR = "/afs/cern.ch/user/v/vgarciap/rtd-calibration-ana/FBG_Sensitivity_Analysis/figures"
df = pd.read_csv(os.path.join(OUTPUT_DIR, "poly2_smoothness_results.csv"))

plt.rcParams.update({
    "font.size": 10.5,
    "font.family": "sans-serif",
    "axes.labelsize": 11.5,
    "axes.titlesize": 12.0,
    "xtick.labelsize": 10.0,
    "ytick.labelsize": 10.0,
    "legend.fontsize": 9.2
})

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16.5, 6.2), dpi=300)

run_markers = {
    "Run 1 (30/04/26)": "o",
    "Run 2 (11/05/26)": "s",
    "Run 3 (12/05/26)": "^"
}

# -------------------------------------------------------------
# PANEL (a): SENSOR 1 (1563.5 nm) - ALL 3 RUNS
# -------------------------------------------------------------
for _, row in df.iterrows():
    run_name = row["run"]
    m = run_markers.get(run_name, "o")
    x, y = row["rms_spl"], row["fbg_rms_s1"]
    is_good = (x <= 1.5) and (row["PTP"] < 150.0)
    
    color = "#2b9348" if is_good else "#d90429"
    edge = "#004b23" if is_good else "#6a040f"
    size = 110 if is_good else 85
    alpha = 0.95 if is_good else 0.8
    
    ax1.scatter(x, y, marker=m, color=color, edgecolor=edge, s=size, alpha=alpha, lw=1.2, zorder=4 if is_good else 3)
    
    # Annotations
    if y < 30.0 and x < 12.0:
        dx, dy = (6, 4)
        if row["name"] in ["P1_R1", "P3_R3"]:
            dy = -13
        elif row["name"] in ["P2_R2", "P3_R2"]:
            dx = -42
        elif row["name"] == "P1_R3":
            dy = 6
        ax1.annotate(row["name"], (x, y), xytext=(dx, dy), textcoords="offset points",
                     fontsize=8.0, fontweight='bold', color='#1f2937')

# Reference lines
ax1.axvline(1.5, color='#023047', linestyle=':', lw=2.0, label=r'RTD Stability Limit ($\sigma \leq 1.5$ mK)', zorder=2)
ax1.axhline(5.0, color='#6c757d', linestyle='--', lw=1.5, label=r'Target Resolution: 5.0 mK', zorder=2)

r1 = df["rms_spl"].corr(df["fbg_rms_s1"])
ax1.set_xlabel('RTD Spline Residual RMS: Non-Smoothness (mK)', fontweight='bold')
ax1.set_ylabel(r'Tracking Residual RMS: $\mathrm{RMS}(T_{\mathrm{FBG}} - T_{\mathrm{RTD}})$ (mK)', fontweight='bold')
ax1.set_title(f'(a) POLY-2 Sensor 1 (1563.5 nm, S = 3.64 pm/K): r = {r1:.2f}', fontweight='bold', pad=10)
ax1.set_xlim(0, 13.5)
ax1.set_ylim(0, 30.0)
ax1.grid(True, linestyle=":", alpha=0.6)

# Custom Legend Panel (a)
legend_elements_a = [
    Line2D([0], [0], marker='s', color='w', markerfacecolor='#2b9348', markeredgecolor='#004b23',
           markersize=10, label='Quiescent / Good Plateaus ($\sigma \leq 1.5$ mK)', lw=0),
    Line2D([0], [0], marker='s', color='w', markerfacecolor='#d90429', markeredgecolor='#6a040f',
           markersize=9, label='Drifting Plateaus ($\sigma > 1.5$ mK)', lw=0),
    Line2D([0], [0], color='#023047', linestyle=':', lw=2.0, label=r'RTD Stability Benchmark (1.5 mK)'),
    Line2D([0], [0], color='#6c757d', linestyle='--', lw=1.5, label=r'Target Resolution (5.0 mK)'),
    Line2D([0], [0], marker='o', color='w', markerfacecolor='#555555', markersize=8, label='Run 1 (30/04/26)', lw=0),
    Line2D([0], [0], marker='s', color='w', markerfacecolor='#555555', markersize=8, label='Run 2 (11/05/26)', lw=0),
    Line2D([0], [0], marker='^', color='w', markerfacecolor='#555555', markersize=8, label='Run 3 (12/05/26)', lw=0),
]
ax1.legend(handles=legend_elements_a, loc='upper left', framealpha=0.92, fontsize=8.8)


# -------------------------------------------------------------
# PANEL (b): SENSOR 0 (1544.0 nm) - RUNS 2 & 3
# -------------------------------------------------------------
df_s0 = df[df["run"] != "Run 1 (30/04/26)"].copy()

for _, row in df_s0.iterrows():
    run_name = row["run"]
    m = run_markers.get(run_name, "o")
    x, y = row["rms_spl"], row["fbg_rms_s0"]
    is_good = (x <= 1.5) and (row["PTP"] < 150.0)
    
    color = "#2b9348" if is_good else "#d90429"
    edge = "#004b23" if is_good else "#6a040f"
    size = 110 if is_good else 85
    alpha = 0.95 if is_good else 0.8
    
    ax2.scatter(x, y, marker=m, color=color, edgecolor=edge, s=size, alpha=alpha, lw=1.2, zorder=4 if is_good else 3)
    
    if y < 25.0 and x < 11.0:
        dx, dy = (6, 4)
        if row["name"] in ["P1_R3", "P3_R3"]:
            dy = -13
        elif row["name"] in ["P2_R2", "P3_R2"]:
            dx = -42
        ax2.annotate(row["name"], (x, y), xytext=(dx, dy), textcoords="offset points",
                     fontsize=8.0, fontweight='bold', color='#1f2937')

ax2.axvline(1.5, color='#023047', linestyle=':', lw=2.0, label=r'RTD Stability Limit ($\sigma \leq 1.5$ mK)', zorder=2)
ax2.axhline(5.0, color='#6c757d', linestyle='--', lw=1.5, label=r'Target Resolution: 5.0 mK', zorder=2)

r0 = df_s0["rms_spl"].corr(df_s0["fbg_rms_s0"])
ax2.set_xlabel('RTD Spline Residual RMS: Non-Smoothness (mK)', fontweight='bold')
ax2.set_ylabel(r'Tracking Residual RMS: $\mathrm{RMS}(T_{\mathrm{FBG}} - T_{\mathrm{RTD}})$ (mK)', fontweight='bold')
ax2.set_title(f'(b) POLY-2 Sensor 0 (1544.0 nm, S = 3.64 pm/K): r = {r0:.2f}', fontweight='bold', pad=10)
ax2.set_xlim(0, 11.5)
ax2.set_ylim(0, 20.0)
ax2.grid(True, linestyle=":", alpha=0.6)

legend_elements_b = [
    Line2D([0], [0], marker='s', color='w', markerfacecolor='#2b9348', markeredgecolor='#004b23',
           markersize=10, label='Quiescent / Good Plateaus ($\sigma \leq 1.5$ mK)', lw=0),
    Line2D([0], [0], marker='s', color='w', markerfacecolor='#d90429', markeredgecolor='#6a040f',
           markersize=9, label='Drifting Plateaus ($\sigma > 1.5$ mK)', lw=0),
    Line2D([0], [0], color='#023047', linestyle=':', lw=2.0, label=r'RTD Stability Benchmark (1.5 mK)'),
    Line2D([0], [0], color='#6c757d', linestyle='--', lw=1.5, label=r'Target Resolution (5.0 mK)'),
    Line2D([0], [0], marker='s', color='w', markerfacecolor='#555555', markersize=8, label='Run 2 (11/05/26)', lw=0),
    Line2D([0], [0], marker='^', color='w', markerfacecolor='#555555', markersize=8, label='Run 3 (12/05/26)', lw=0),
]
ax2.legend(handles=legend_elements_b, loc='upper left', framealpha=0.92, fontsize=8.8)

# Note on Run 1
ax2.text(0.97, 0.05, "Note: Run 1 excluded for Sensor 0\ndue to optical polarization splitting",
         transform=ax2.transAxes, fontsize=8.5, ha='right', va='bottom',
         bbox=dict(boxstyle='round,pad=0.5', facecolor='#fff3cd', edgecolor='#ffeeba', lw=1.0))

plt.suptitle("POLY-2 Fiber (Polyimide 200 µm): Tracking RMS vs. RTD Smoothness per Sensor", 
             fontsize=13.5, fontweight='bold', y=0.995)

plt.tight_layout(rect=[0, 0, 1, 0.97])

png_out = os.path.join(OUTPUT_DIR, "poly2_smoothness_no_cuts.png")
pdf_out = os.path.join(OUTPUT_DIR, "poly2_smoothness_no_cuts.pdf")
plt.savefig(png_out, bbox_inches='tight')
plt.savefig(pdf_out, bbox_inches='tight')
plt.savefig("/afs/cern.ch/user/v/vgarciap/.gemini/antigravity-ide/brain/81cafc34-7bab-4d53-9c9d-8bd02d211614/poly2_smoothness_no_cuts.png", bbox_inches='tight')
print(f"Generated POLY-2 dual-sensor plot with 1.5 mK benchmark and colored good plateaus: S1 r={r1:.2f}, S0 r={r0:.2f}", flush=True)
