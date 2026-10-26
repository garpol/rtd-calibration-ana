#!/usr/bin/env python3
"""Builds slides/rtd_plateau_quality_all_fibers.tex from the unified CSV and figures."""
import os, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(HERE, "..", "figures")
d = pd.read_csv(os.path.join(F, "unified_fiber_comparison.csv"))
# Sort from best to worst FBG tracking resolution in good plateaus
d = d.sort_values(by="fbg_rms_good_mean", ascending=True)

rows = []
peek7_done = False
for _, r in d.iterrows():
    if r.fiber == 'PEEK-7':
        if not peek7_done:
            good = f"{r.fbg_rms_good_mean:.1f} $\\pm$ {r.fbg_rms_good_std:.1f}"
            rows.append(f"{r.fiber} & S1–S3 (identical)$^\\dagger$ & {int(r.n_good)}/{int(r.n_plateaus)} & {r.rtd_spline_rms_median:.2f} & "
                        f"{good} & {r.fbg_rms_all_median:.1f} & {r.pearson_r:.2f} \\\\")
            peek7_done = True
    else:
        good = "--" if pd.isna(r.fbg_rms_good_mean) else f"{r.fbg_rms_good_mean:.1f} $\\pm$ {r.fbg_rms_good_std:.1f}"
        if r.fiber == 'POLY-2' and r.sensor == 0:
            sensor_lbl = f"S{r.sensor}$^*$"
        elif r.fiber == 'FBGS-2' and r.sensor in (0, 2):
            sensor_lbl = f"S{r.sensor}$^\\ddagger$"
        elif r.fiber == 'PEEK-4' and r.sensor == 1:
            sensor_lbl = f"S{r.sensor}$^\\S$"
        elif r.fiber == 'DW-3' and r.sensor == 4:
            sensor_lbl = f"S{r.sensor}$^\\parallel$"
        else:
            sensor_lbl = f"S{r.sensor}"
        rows.append(f"{r.fiber} & {sensor_lbl} & {int(r.n_good)}/{int(r.n_plateaus)} & {r.rtd_spline_rms_median:.2f} & "
                    f"{good} & {r.fbg_rms_all_median:.1f} & {r.pearson_r:.2f} \\\\")
table = "\n".join(rows)

def fig(title, path, note=""):
    if note:
        return (f"\\begin{{frame}}{{{title}}}\n"
                f"\\centering\n"
                f"\\includegraphics[width=\\textwidth,height=0.70\\textheight,keepaspectratio]{{{path}}}\n\n"
                f"\\vspace{{1.0mm}}\n"
                f"{{\\scriptsize {note}\\par}}\n"
                f"\\end{{frame}}\n")
    else:
        return (f"\\begin{{frame}}{{{title}}}\n"
                f"\\centering\n"
                f"\\includegraphics[width=\\textwidth,height=0.78\\textheight,keepaspectratio]{{{path}}}\n"
                f"\\end{{frame}}\n")

# Order follows original repeatability report:
# 1. DW-3, 2. PEEK-3, 3. FBGS-2, 4. PEEK-7, 5. PEEK-1, 6. POLY-2, 7. PEEK-4
FIBERS_STANDARD = [
  ("DW-3 (ORMOCER)", "../figures/dw3_smoothness_no_cuts.pdf", [f"dw3_sensor{s}_splines_diagnostic_grid" for s in (1, 2, 3, 4)], ""),
  ("PEEK-3 (200 \\textmu m)", "../figures/unified_peek3_summary.pdf", ["peek3_all_plateaus_spline_grid"], ""),
  ("FBGS-2 (ORMOCER 200 \\textmu m)", "../figures/fbgs2_smoothness_no_cuts.pdf", [f"fbgs2_sensor{s}_splines_diagnostic_grid" for s in (0, 1, 2, 3)],
   "FBGS-2: S0 average is driven by P1\\_R2 glitch and P8\\_R3 jump; S2 average is driven by P8\\_R3 jump. Median RMS across all plateaus is 5.7--7.2 mK."),
  ("PEEK-7 (450 \\textmu m)", "../figures/peek7_smoothness_no_cuts.pdf", [f"peek7_sensor{s}_splines_diagnostic_grid" for s in (1, 2, 3)],
   r"Reference RTD-6 (Capsule). Thermal lag = 0.0 s. Homogeneous RMS across S1–S3 (17.5 mK) is not representative of intrinsic tracking (FBG residual dominated by RTD variation, $\mathrm{RMS} \approx \mathrm{PTP}/\sqrt{12}$; under study)."),
  ("PEEK-1 (450 \\textmu m)", "../figures/unified_peek1_summary.pdf", ["peek1_all_plateaus_spline_grid"],
   "PEEK-1: Early/premature 2024 campaign, particularly Runs 2 and 3 with few and poorly defined plateaus (cryostat bath instability / limited settling)."),
  ("POLY-2 (Polyimide 200 \\textmu m)", "../figures/unified_poly2_summary.pdf", [f"poly2_sensor{s}_splines_diagnostic_grid" for s in (0, 1)],
   "Sensor 0: Run 1 excluded due to hardware acquisition failure in channel S0; evaluated on Runs 2 \\& 3. Channel S1 was acquired independently across all runs; its variance ($8.0 \\pm 10.0$ mK) is driven by P9\\_R1 ($22.9$ mK; median RMS is $6.7$ mK)."),
]

body = []
for title, summary_fig, grids, note in FIBERS_STANDARD:
    body.append(f"\\section{{{title}}}")
    body.append(fig(f"{title} -- summary", summary_fig, note))
    for g in grids:
        lab = (g.split("_")[1].replace("sensor", "Sensor ") if "sensor" in g else ("Sensor 0" if ("peek1" in g or "peek3" in g) else "all plateaus"))
        body.append(fig(f"{title} -- plateaus ({lab})", f"../figures/{g}.pdf"))

# PEEK-4 Section at the end with dedicated blocks per sensor
body.append(r"\section{PEEK-4 (450 \textmu m)}")
# Sensor 0 block
body.append(fig(r"PEEK-4 (450 \textmu m) -- Sensor 0 summary", 
                "../figures/unified_peek4_sensor0_summary.pdf", 
                r"Sensor 0 (FBG-1, $\lambda \approx 1532$ nm, $S \approx 18.23$ pm/K): tracking resolution in good plateaus is $3.45 \pm 1.13$ mK."))
body.append(fig(r"PEEK-4 (450 \textmu m) -- Sensor 0 plateaus", 
                "../figures/peek4_sensor0_splines_diagnostic_grid.pdf"))

# Sensor 1 block
body.append(fig(r"PEEK-4 (450 \textmu m) -- Sensor 1 summary", 
                "../figures/unified_peek4_sensor1_summary.pdf", 
                r"Sensor 1 (FBG-2, $\lambda \approx 1535$ nm, $S \approx 19.58$ pm/K): tracking resolution in good plateaus is $12.52 \pm 7.24$ mK (good plateaus: Run 1 16–19 mK, Run 2 1.3 and 19.3 mK, Run 3 3.3–6.4 mK; sensor-specific calibration / optical alignment discrepancy under study)."))
body.append(fig(r"PEEK-4 (450 \textmu m) -- Sensor 1 plateaus", 
                "../figures/peek4_sensor1_splines_diagnostic_grid.pdf"))

# Append Conclusions section
body.append(r"""\section{Conclusions}
\begin{frame}[shrink=8]{Conclusions: thermal tracking and 20 mK gradient resolution}
\scriptsize
\begin{itemize}
  \setlength{\itemsep}{0pt}
  \setlength{\parskip}{0pt}
  \setlength{\parsep}{0pt}
  \item \textbf{Feasibility for 20 mK gradient detection}:
    \begin{itemize}
      \setlength{\itemsep}{0pt}\setlength{\parskip}{0pt}
      \item Target gradient requirement: $\Delta T = 20$ mK.
      \item 5 sensors achieve $\langle\mathrm{RMS}\rangle_\mathrm{good} < 5$ mK in stable plateaus:
            DW-3 S4 ($3.3 \pm 1.8$ mK, $n=2$), PEEK-4 S0 ($3.5 \pm 1.1$ mK, $n=11$), POLY-2 S0 ($3.6 \pm 0.5$ mK, $n=2$), PEEK-1 S0 ($4.1 \pm 2.0$ mK, $n=9$), DW-3 S3 ($4.9 \pm 2.7$ mK, $n=4$).
      \item Corresponding signal-to-noise ratio: $\mathrm{SNR} = \Delta T / \sigma \approx 4.1$--$6.0$ ($>4\sigma$ discrimination), noting limited statistics ($n=2$) for DW-3 S4 and POLY-2 S0.
    \end{itemize}

  \item \textbf{Cryostat bath stability as reference baseline}:
    \begin{itemize}
      \setlength{\itemsep}{0pt}\setlength{\parskip}{0pt}
      \item RTD spline residual floor $\sigma_\mathrm{spl} \approx 1.2$--$1.6$ mK (PEEK runs), $1.7$--$2.4$ mK (others).
      \item Observed tracking RMS ($3.3$--$4.9$ mK) includes this reference floor; intrinsic FBG noise is strictly bounded by these values.
      \item Yield of quiescent plateaus (campaign level): PEEK-3 (61\%, 11/18), PEEK-4 (55\%, 11/20), PEEK-1 (53\%, 9/17), PEEK-7 (45\%, 9/20), DW-3 / POLY-2 / FBGS-2 (17--32\%).
    \end{itemize}

  \item \textbf{Coating and channel observations}:
    \begin{itemize}
      \setlength{\itemsep}{0pt}\setlength{\parskip}{0pt}
      \item PEEK-4 S0 and PEEK-1 (450 \textmu m) reach $3.5$--$4.1$ mK, versus $8.0$ mK for PEEK-3 (200 \textmu m). Other 450 \textmu m sensors (PEEK-4 S1, PEEK-7) do not reproduce this ($12.5$ and $17.5$ mK; see notes), so coating thickness alone does not explain the spread.
      \item DW-3 and POLY-2 exhibit individual sensors reaching $\sim 3.5$ mK, with notable channel-to-channel dispersion.
      \item Discrepancies under investigation: PEEK-7 uniform residuals (17.5 mK across S1–S3; FBG residual dominated by RTD variation, $\mathrm{RMS} \approx \mathrm{PTP}/\sqrt{12}$; under study) and PEEK-4 S1 run-to-run dispersion (good plateaus: Run 1 16–19 mK, Run 2 1.3 and 19.3 mK, Run 3 3.3–6.4 mK; sensor-specific calibration / optical alignment discrepancy under study).
    \end{itemize}
\end{itemize}
\end{frame}""")

tex = r"""\documentclass[aspectratio=169,10pt]{beamer}
\usetheme{default}
\usecolortheme{dove}
\setbeamertemplate{navigation symbols}{}
\setbeamertemplate{footline}[frame number]
\usepackage[utf8]{inputenc}
\usepackage{booktabs,graphicx}
\title{RTD plateau quality and FBG tracking\\\large All fibers with a unified analysis}
\author{Victoria Garc\'ia Pol}
\date{\today}
\begin{document}
\frame{\titlepage}

\begin{frame}{Common analysis criteria (all fibers)}
\scriptsize
\begin{itemize}
  \setlength{\itemsep}{0.5pt}
  \item \textbf{Plateaus}: manual windows defined in each campaign, evaluated over steady-state intervals:
    \begin{itemize}
      \item PEEK-4, PEEK-1, PEEK-3, POLY-2, DW-3: initial settling trimmed (30--120~s depending on duration), resulting in standardized evaluation windows per run (e.g., 8--9~min in PEEK-4; 7.0 / 6.0 / 1.5~min in PEEK-3 R1/R2/R3; 3.5--5~min in DW-3).
      \item PEEK-7 and FBGS-2: evaluated over full notebook manual windows (no settling trim applied, e.g., 14 / 3 / 9~min in PEEK-7).
      \item For short windows ($< 2.5$~min, e.g., PEEK-3 R3 at 1.5~min), the spline uses 1 internal knot, capturing overall linear drift.
    \end{itemize}
  \item \textbf{Reference}: capsule RTD of each campaign.
  \item \textbf{Time alignment}: official \texttt{TIME\_SHIFT} of each run; \textbf{thermal lag = 0 s} for all fibers (PEEK-7 under investigation; see notes).
  \item \textbf{RTD non-smoothness}: $\sigma_\mathrm{spl}$ = RMS of residuals w.r.t.\ a cubic smoothing spline (1 knot / 2.5 min).
  \item \textbf{Intra-plateau drift}: $\mathrm{PTP} = \max(T_\mathrm{RTD}) - \min(T_\mathrm{RTD})$ (peak-to-peak total span).
  \item \textbf{Color benchmark (NO data cuts applied)}:
    \begin{itemize}
      \item \textbf{Green (quiescent / good)}: $\sigma_\mathrm{spl} \le 1.5$ mK \textbf{and} $\mathrm{PTP} < 150$ mK.
      \item \textbf{Red (drifting / turbulent)}: $\sigma_\mathrm{spl} > 1.5$ mK \textbf{or} $\mathrm{PTP} \ge 150$ mK.
      \item \textit{Note: PEEK-7 P4\_R1 ($\mathrm{PTP} = 523$~mK) and PEEK-4 P7\_R3 ($\mathrm{PTP} = 216$~mK) satisfy $\sigma_\mathrm{spl} \le 1.5$~mK but are marked drifting (red) due to $\mathrm{PTP} \ge 150$~mK drift.}
      \item \textit{All plateaus remain in plots and statistics; colors indicate thermal stability.}
    \end{itemize}
  \item \textbf{Tracking metric}: $\mathrm{RMS}(T_\mathrm{FBG}-T_\mathrm{RTD})$ inside each plateau (offsets removed).
  \item \textbf{Analyzed fibers}: DW-3 (200 \textmu m), PEEK-3 (200 \textmu m), FBGS-2 (200 \textmu m), PEEK-7 (450 \textmu m), PEEK-1 (450 \textmu m), POLY-2 (200 \textmu m), PEEK-4 (450 \textmu m).
\end{itemize}
\end{frame}

\begin{frame}{RTD plateau quality per campaign}
\centering
\includegraphics[width=\textwidth,height=0.78\textheight,keepaspectratio]{../figures/unified_rtd_plateau_quality.pdf}\par
\vspace{1mm}
{\scriptsize PEEK campaigns: median $\sigma_\mathrm{spl}\approx1.2$--$1.6$ mK, 45--61\% good plateaus.
POLY-2 / DW-3 / FBGS-2: median $1.7$--$2.4$ mK, 17--32\% good. The RTD itself is less stable in those campaigns, independently of the fiber.\par}
\end{frame}

\begin{frame}{Summary table: ranked by FBG resolution (lag = 0 s, no cuts)}
\centering
\setlength{\tabcolsep}{2.5pt}
\scriptsize
\begin{tabular}{llcccccc}
\toprule
Fiber & Sensor & Good/All & median $\sigma_\mathrm{spl}$ [mK] & $\langle\mathrm{RMS}(T_\mathrm{FBG}-T_\mathrm{RTD})\rangle_\mathrm{good}$ [mK] & median $\mathrm{RMS}_\mathrm{all}$ [mK] & $r$ \\
\midrule
""" + table + r"""
\bottomrule
\end{tabular}\par
\vspace{1.0mm}
{\tiny
$^*$POLY-2 S0: Run 1 excluded due to hardware acquisition failure in channel S0; evaluated on Runs 2 \& 3.\par
$^\dagger$PEEK-7 (S1–S3): Homogeneous 17.5 mK residual across all sensors at lag = 0 s is not representative of intrinsic tracking (FBG residual dominated by RTD variation, $\mathrm{RMS} \approx \mathrm{PTP}/\sqrt{12}$; under study).\par
$^\ddagger$FBGS-2: Good-plateau averages driven by hardware events (S0: P1\_R2 and P8\_R3; S2: P8\_R3). Median RMS across all plateaus is 5.7--7.2 mK.\par
$^\S$ PEEK-4 S1: Good plateaus: Run 1 16–19 mK, Run 2 1.3 and 19.3 mK, Run 3 3.3–6.4 mK (sensor-specific calibration / optical alignment discrepancy under study).\par
$^\parallel$ DW-3 S4: Evaluated on 14 plateaus (Run 1 had only 3 FBGs in range; S4 was acquired on Runs 2 \& 3).\par
}
\end{frame}

\begin{frame}{Global comparison: FBG tracking resolution vs 20 mK gradient target}
\centering
\includegraphics[width=0.96\textwidth,height=0.72\textheight,keepaspectratio]{../figures/unified_fbg_tracking_resolution.pdf}

\vspace{1.5mm}
{\scriptsize Quiescent plateaus ($\sigma_\mathrm{spl} \le 1.5$ mK) in green; turbulent/drifting in red. 5 sensors achieve $\langle\mathrm{RMS}\rangle_\mathrm{good} < 5$ mK ($\mathrm{SNR} > 4$ for a 20 mK gradient). PEEK-7 residuals under investigation.\par}
\end{frame}

""" + "\n".join(body) + r"""
\end{document}
"""

with open(os.path.join(HERE, "rtd_plateau_quality_all_fibers.tex"), "w") as f:
    f.write(tex)

print("tex written successfully!")
