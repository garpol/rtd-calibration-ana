#!/usr/bin/env python3
"""
RMS de la diferencia de temperatura vs distancia en la corona circular (comparación con simulaciones CFD de Vigo).

Usa el pipeline oficial (Logfile, Run, sensors.yaml):
  - Filtra runs válidos de calibración en LN2 (Type == 'Cal', Liquid Media == 'LN2', Selection != 'BAD', sin '_pre').
  - Verifica que el CalibSet tenga 0 sensores descartados en sensors.yaml (12 sensores sanos en la corona, canales 1..12).
  - Ventana por defecto: últimos 20 minutos del run (igual que Run.stat_err_offsets(tini=-20, tend=0) en src/run.py),
    con opción --window 20-40 para usar la ventana fija 20–40 min desde el inicio.
  - Para cada par (i, ref) en la corona (canales 1..12):
        d_i(t) = T_i(t) - T_ref(t)
        RMS_i  = sqrt( mean( (d_i(t) - mean(d_i))^2 ) )   [= epsilon_{i,ref} en mK]
  - Posición relativa a lo largo de la corona: k in [-6, ..., 0, ..., +6] (paso arbitrario = 1 entre vecinos, 30 deg).

Uso:
  python RTD_Calibration_VGP/scripts/vigo_rms_vs_distance.py --rank
  python RTD_Calibration_VGP/scripts/vigo_rms_vs_distance.py --set 59 --ref 11
  python RTD_Calibration_VGP/scripts/vigo_rms_vs_distance.py --set 59 --ref auto
"""
import argparse
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

REPO_PKG = Path(__file__).resolve().parents[1]          # .../RTD_Calibration_VGP
WORKSPACE = REPO_PKG.parent                              # .../rtd-calibration-ana
if str(WORKSPACE) not in sys.path:
    sys.path.insert(0, str(WORKSPACE))

from RTD_Calibration_VGP.src.logfile import Logfile
from RTD_Calibration_VGP.src.run import Run

DATA_CALIBS = REPO_PKG / "data" / "temperature_files" / "RTD_Calibs"
LOGFILE_PATH = REPO_PKG / "data" / "LogFile.csv"
SENSORS_YAML = REPO_PKG / "config" / "sensors.yaml"
OUTDIR = REPO_PKG / "notebooks" / "Plots" / "vigo"
N_CROWN = 12


def load_sensors_meta() -> dict:
    if not SENSORS_YAML.exists():
        return {}
    with open(SENSORS_YAML, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    raw_sets = data.get("sensors", {}).get("sets", {})
    return {int(float(k)): v for k, v in raw_sets.items()}


def index_local_files() -> dict[str, Path]:
    if not DATA_CALIBS.exists():
        return {}
    return {p.stem: p for p in DATA_CALIBS.rglob("*.txt")}


def filter_good_ln2_runs(lf_df: pd.DataFrame, set_id: int) -> pd.DataFrame:
    cset = pd.to_numeric(lf_df["CalibSetNumber"], errors="coerce")
    sub = lf_df[cset == float(set_id)].copy()
    sub = sub[sub["Filename"].notna()]
    if "Type" in sub.columns:
        sub = sub[sub["Type"].astype(str).str.strip() == "Cal"]
    if "Liquid Media" in sub.columns:
        sub = sub[sub["Liquid Media"].fillna("LN2").astype(str).str.strip().str.upper() == "LN2"]
    sub = sub[sub["Selection"].fillna("").astype(str).str.strip().str.upper() != "BAD"]
    for kw in ("pre", "st", "lar"):
        sub = sub[~sub["Filename"].astype(str).str.lower().str.contains(kw, regex=False)]
    return sub


def fast_load_txt(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, sep="\t", header=None).iloc[:, :16]
    df.columns = ["Date", "Time"] + [f"channel_{i}" for i in range(1, 15)]
    dt = pd.to_datetime(df["Date"] + " " + df["Time"], format="%m/%d/%Y %I:%M:%S %p", errors="coerce")
    if dt.isna().any():
        dt = dt.fillna(pd.to_datetime(df["Date"] + " " + df["Time"], format="%m/%d/%Y %H:%M:%S", errors="coerce"))
    if dt.isna().any():
        dt = dt.fillna(pd.to_datetime(df["Date"] + " " + df["Time"], dayfirst=True, errors="coerce"))
    df = df.loc[dt.notna()].drop(columns=["Date", "Time"]).astype(float)
    df.index = dt[dt.notna()]
    df = df.sort_index()
    return df.where((df >= 60.0) & (df <= 350.0)).dropna(how="all")


def slice_window(df: pd.DataFrame, mode: str = "last20") -> tuple[pd.DataFrame, float]:
    t0, t1 = df.index.min(), df.index.max()
    dur_min = (t1 - t0).total_seconds() / 60.0
    if mode == "20-40" and dur_min >= 40.0:
        a, b = t0 + pd.Timedelta(minutes=20), t0 + pd.Timedelta(minutes=40)
    else:
        a, b = max(t0, t1 - pd.Timedelta(minutes=20)), t1
    return df.loc[(df.index >= a) & (df.index <= b)], dur_min


def compute_crown_rms_matrix_via_run(filename: str, lf_df: pd.DataFrame, window_mode: str = "last20"):
    """Load and validate a run using src/run.py (Run) and return (Run, rms_mK_12x12, dur_min)."""
    r = Run(filename, lf_df)
    if r.temperature_data is None or r.temperature_data.empty:
        raise ValueError(f"Empty temperature data for {filename}")
    r.temperature_data = r.temperature_data.sort_index()
    r.associate_sensors()
    r.read_run_info()
    r.filter_faulty_channels()

    t0, t1 = r.temperature_data.index.min(), r.temperature_data.index.max()
    dur_min = (t1 - t0).total_seconds() / 60.0

    if window_mode == "last20":
        # Match exact last-20-min window for both mean offset and RMS (Run.stat_err_offsets(tini=-20, tend=0))
        r.offsets(tini=max(0.0, dur_min - 20.0), tend=dur_min)
        rms_df = r.stat_err_offsets(tini=-20, tend=0)
    else:
        r.offsets(tini=20, tend=40)
        w, _ = slice_window(r.temperature_data, mode="20-40")
        sensors = [r.sensor_mapping[f"channel_{i}"] for i in range(1, 15)]
        rms_df = pd.DataFrame(0.0, index=sensors, columns=sensors)
        for i, s1 in enumerate(sensors):
            for j, s2 in enumerate(sensors):
                if i < j:
                    d = w[s1] - w[s2] - r.offsets_data.loc[s1, s2]
                    val = float(np.sqrt((d ** 2).mean()))
                    rms_df.loc[s1, s2] = val
                    rms_df.loc[s2, s1] = val

    crown_ids = [r.sensor_mapping[f"channel_{i}"] for i in range(1, N_CROWN + 1)]
    all14_ids = [r.sensor_mapping[f"channel_{i}"] for i in range(1, 15)]
    rms_crown_mK = rms_df.loc[crown_ids, crown_ids].to_numpy(dtype=float) * 1e3
    rms_all14_mK = rms_df.loc[all14_ids, all14_ids].to_numpy(dtype=float) * 1e3
    off_all14_mK = r.offsets_data.loc[all14_ids, all14_ids].to_numpy(dtype=float) * 1e3
    return r, crown_ids, rms_crown_mK, dur_min, rms_all14_mK, off_all14_mK


def rms_profile_from_matrix(rms_mK: np.ndarray, ref_ch: int) -> dict[int, float]:
    """Return signed crown position k in [-5..+6] -> RMS [mK] for 1-based ref_ch."""
    r_idx = ref_ch - 1
    out = {}
    for i in range(N_CROWN):
        if i == r_idx:
            continue
        k = (i - r_idx) % N_CROWN
        if k > N_CROWN // 2:
            k -= N_CROWN
        out[k] = float(rms_mK[i, r_idx])
    return out


def best_reference_channel(rms_matrices: list[np.ndarray]) -> tuple[int, float, float]:
    """Select the crown channel (1..12) maximizing the worst-run Pearson correlation with |k|."""
    best_ch, best_min, best_mean = 1, -2.0, -2.0
    for ch in range(1, N_CROWN + 1):
        corrs = []
        for mat in rms_matrices:
            prof = rms_profile_from_matrix(mat, ch)
            ks = np.array([abs(k) for k in prof.keys()], dtype=float)
            vs = np.array(list(prof.values()), dtype=float)
            corrs.append(float(np.corrcoef(ks, vs)[0, 1]))
        if min(corrs) > best_min:
            best_ch, best_min, best_mean = ch, min(corrs), float(np.mean(corrs))
    return best_ch, best_min, best_mean


def rank_sets(lf_df: pd.DataFrame, window_mode: str = "last20") -> pd.DataFrame:
    sensors_meta = load_sensors_meta()
    file_map = index_local_files()
    csets = pd.to_numeric(lf_df["CalibSetNumber"], errors="coerce").dropna()
    set_ids = sorted({int(s) for s in csets if float(s).is_integer() and 0 < s < 100})

    dist_mat = np.array([[min(abs(i - j), N_CROWN - abs(i - j)) for j in range(N_CROWN)] for i in range(N_CROWN)])
    off_diag = dist_mat > 0

    rows = []
    for sid in set_ids:
        runs = filter_good_ln2_runs(lf_df, sid)
        if len(runs) < 4:
            continue
        paths = [file_map.get(str(fn).strip()) for fn in runs["Filename"].head(4)]
        if any(p is None for p in paths):
            continue

        meta = sensors_meta.get(sid, {})
        discarded = meta.get("discarded", []) or []
        rnd = meta.get("round", "?")

        mats, durs, drifts = [], [], []
        nans = 0
        ok = True
        for p in paths:
            try:
                df = fast_load_txt(p)
            except Exception:
                ok = False
                break
            if df.empty:
                ok = False
                break
            w, dur = slice_window(df, mode=window_mode)
            if len(w) < 100:
                ok = False
                break
            crown = w[[f"channel_{i}" for i in range(1, N_CROWN + 1)]]
            nans += int(crown.isna().sum().sum())
            if nans > 0:
                ok = False
                break
            durs.append(dur)
            arr_mK = crown.to_numpy(dtype=float) * 1e3
            tmin = (crown.index - crown.index[0]).total_seconds() / 60.0
            drifts.append(abs(float(np.polyfit(tmin, arr_mK.mean(axis=1), 1)[0])))
            diff = arr_mK[:, :, None] - arr_mK[:, None, :]
            mats.append(diff.std(axis=0))

        if not ok or min(durs) < 39.5:
            continue

        all_corrs = [float(np.corrcoef(dist_mat[off_diag], m[off_diag])[0, 1]) for m in mats]
        best_ch, ref_min_r, ref_mean_r = best_reference_channel(mats)
        d1_vals = [float(m[dist_mat == 1].mean()) for m in mats]
        d6_vals = [float(m[dist_mat == 6].mean()) for m in mats]
        dates = runs["Date"].head(4).unique().tolist()

        rows.append({
            "Set": sid,
            "Round": str(rnd),
            "GoodRuns": len(runs),
            "Discarded": len(discarded),
            "SameDay": len(dates) == 1,
            "MinDur_m": round(min(durs), 1),
            "MaxDrift_mKm": round(max(drifts), 3),
            "BestRef": f"ch{best_ch}",
            "Ref_r_min": round(ref_min_r, 3),
            "Ref_r_mean": round(ref_mean_r, 3),
            "All12_r_min": round(min(all_corrs), 3),
            "d1_mean_mK": round(float(np.mean(d1_vals)), 3),
            "d6_mean_mK": round(float(np.mean(d6_vals)), 3),
            "RunSpread_d6": round(float(np.std(d6_vals)), 3),
        })

    res = pd.DataFrame(rows)
    # Prioritize 0 discarded sensors, 4 runs on the same day, and strong V correlation across all 4 runs
    res = res.sort_values(
        by=["Discarded", "Ref_r_min", "Ref_r_mean"],
        ascending=[True, False, False],
    )
    return res


def make_plots(lf_df: pd.DataFrame, set_id: int, ref_arg: str, window_mode: str = "last20") -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.labelsize": 10.5,
        "axes.titlesize": 10.5,
        "xtick.direction": "in",
        "ytick.direction": "in",
        "xtick.top": True,
        "ytick.right": True,
        "axes.linewidth": 0.9,
    })

    runs_df = filter_good_ln2_runs(lf_df, set_id).head(4)
    if len(runs_df) < 4:
        raise RuntimeError(f"Set {set_id} has fewer than 4 valid LN2 runs ({len(runs_df)} found).")

    loaded = []
    for _, row in runs_df.iterrows():
        r_obj, crown_ids, rms_mK, dur, rms14_mK, off14_mK = compute_crown_rms_matrix_via_run(
            str(row["Filename"]).strip(), lf_df, window_mode=window_mode
        )
        loaded.append((row, r_obj, crown_ids, rms_mK, dur, rms14_mK, off14_mK))

    mats = [item[3] for item in loaded]
    crown_ids = loaded[0][2]

    if str(ref_arg).lower() == "auto":
        ref_ch, _, _ = best_reference_channel(mats)
    else:
        ref_ch = int(ref_arg)
    ref_id = crown_ids[ref_ch - 1]

    colors = ["#1b4f72", "#b03a2e", "#1e8449", "#6c3483"]
    markers = ["o", "s", "^", "D"]
    win_label = "last 20 min" if window_mode == "last20" else "20–40 min"
    date_str = str(runs_df.iloc[0]["Date"]).strip()

    OUTDIR.mkdir(parents=True, exist_ok=True)

    # --- Figure 1: Clean single-panel plot of the 4 V's (direct comparison for Vigo) ---
    fig1, ax = plt.subplots(figsize=(6.6, 4.4))
    csv_rows = []

    for c, m, (row, _, _, rms_mK, dur, _, _) in zip(colors, markers, loaded):
        n_run = int(float(row["N_Run"]))
        prof = rms_profile_from_matrix(rms_mK, ref_ch)
        ks = list(range(-6, 7))
        vals = []
        for k in ks:
            if k == 0:
                vals.append(0.0)
            elif k == -6:
                vals.append(prof[6])
            else:
                vals.append(prof[k])

        ax.plot(
            ks, vals,
            marker=m, color=c, lw=1.35, ms=5.2,
            markerfacecolor=c, markeredgewidth=0.6,
            label=f"Run {n_run} ({dur:.0f} min)",
        )

        # Also compute 12-reference folded average for CSV & Panel 2
        dist_mat = np.array([[min(abs(i - j), N_CROWN - abs(i - j)) for j in range(N_CROWN)] for i in range(N_CROWN)])
        d_means = {d: float(rms_mK[dist_mat == d].mean()) for d in range(1, 7)}
        d_stds = {d: float(rms_mK[dist_mat == d].std()) for d in range(1, 7)}

        csv_rows.append({
            "Set": set_id,
            "Run": n_run,
            "Filename": str(row["Filename"]).strip(),
            "Date": str(row["Date"]).strip(),
            "Duration_min": round(dur, 2),
            "Ref_Crown_Channel": ref_ch,
            "Ref_RTD_ID": ref_id,
            **{f"rel_pos_{k:+d}_mK": round(v, 4) for k, v in zip(ks, vals)},
            **{f"avg12_d{d}_mean_mK": round(d_means[d], 4) for d in range(1, 7)},
            **{f"avg12_d{d}_std_mK": round(d_stds[d], 4) for d in range(1, 7)},
        })

    ax.set_xticks(range(-6, 7))
    ax.set_xlim(-6.4, 6.4)
    ax.set_ylim(0, None)
    ax.set_xlabel("Relative position along 12-RTD crown (sensor spacing = 1, 30°/step)")
    ax.set_ylabel(r"RMS of $\Delta T_i(t) = T_i(t) - T_{\mathrm{ref}}(t)$  [mK]")
    ax.set_title(
        f"Calibration Set {set_id} ({date_str}, LN$_2$) — Ref: Ch {ref_ch} (RTD {ref_id}), {win_label}",
        fontsize=10.2, pad=8,
    )
    ax.grid(True, linestyle="--", linewidth=0.5, alpha=0.35)
    ax.legend(frameon=True, facecolor="white", edgecolor="0.82", fontsize=8.8, loc="upper center")
    fig1.tight_layout()

    out_single = OUTDIR / f"Set{set_id}_4runs_V_ref{ref_ch}.png"
    fig1.savefig(out_single, dpi=250)
    fig1.savefig(out_single.with_suffix(".pdf"))
    plt.close(fig1)

    # --- Figure 2: Two-panel plot (Left: Fixed reference V; Right: Averaged over all 12 crown references) ---
    fig2, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.4), gridspec_kw={"width_ratios": [1.3, 1.0]})

    dist_mat = np.array([[min(abs(i - j), N_CROWN - abs(i - j)) for j in range(N_CROWN)] for i in range(N_CROWN)])

    for c, m, (row, _, _, rms_mK, dur, _, _) in zip(colors, markers, loaded):
        n_run = int(float(row["N_Run"]))
        prof = rms_profile_from_matrix(rms_mK, ref_ch)
        ks = list(range(-6, 7))
        vals = [0.0 if k == 0 else (prof[6] if k == -6 else prof[k]) for k in ks]

        ax1.plot(ks, vals, marker=m, color=c, lw=1.3, ms=5.0, label=f"Run {n_run} ({dur:.0f} min)")

        dd = list(range(0, 7))
        means = [0.0] + [float(rms_mK[dist_mat == d].mean()) for d in range(1, 7)]
        sems = [0.0] + [float(rms_mK[dist_mat == d].std() / np.sqrt(np.sum(dist_mat == d) // 2)) for d in range(1, 7)]
        ax2.errorbar(
            dd, means, yerr=sems,
            marker=m, color=c, lw=1.3, ms=5.0, capsize=2.5, elinewidth=0.9,
            label=f"Run {n_run}",
        )

    ax1.set_xticks(range(-6, 7))
    ax1.set_xlim(-6.4, 6.4)
    ax1.set_ylim(0, None)
    ax1.set_xlabel("Relative position along crown (spacing = 1)")
    ax1.set_ylabel(r"RMS of $T_i(t) - T_{\mathrm{ref}}(t)$  [mK]")
    ax1.set_title(f"Single crown reference: Ch {ref_ch} (RTD {ref_id})", fontsize=10)
    ax1.grid(True, linestyle="--", linewidth=0.5, alpha=0.35)
    ax1.legend(frameon=True, facecolor="white", edgecolor="0.82", fontsize=8.5, loc="upper center")

    ax2.set_xticks(range(0, 7))
    ax2.set_xlim(-0.3, 6.3)
    ax2.set_ylim(0, None)
    ax2.set_xlabel("Circular distance $d$ along crown (steps of 30°)")
    ax2.set_ylabel("Mean pairwise RMS  [mK]")
    ax2.set_title("Averaged over all 12 crown sensors (mean ± SEM)", fontsize=10)
    ax2.grid(True, linestyle="--", linewidth=0.5, alpha=0.35)
    ax2.legend(frameon=True, facecolor="white", edgecolor="0.82", fontsize=8.5, loc="lower right")

    fig2.suptitle(
        f"Calibration Set {set_id} ({date_str}) — LN$_2$ bath, 12-RTD crown (Ø 7 cm Al capsule), {win_label}",
        fontsize=10.8, y=0.97,
    )
    fig2.tight_layout(rect=[0, 0, 1, 0.94])

    out_dual = OUTDIR / f"Set{set_id}_rms_vs_crown_distance_ref{ref_ch}.png"
    fig2.savefig(out_dual, dpi=250)
    fig2.savefig(out_dual.with_suffix(".pdf"))
    plt.close(fig2)

    csv_path = OUTDIR / f"Set{set_id}_rms_vs_distance_ref{ref_ch}.csv"
    pd.DataFrame(csv_rows).to_csv(csv_path, index=False)

    # --- Figure 3: Clean 2x2 spatiotemporal heatmap of crown temperature anomaly (channels 1..12 vs time) ---
    anom_grids = []
    for row, r_obj, c_ids, _, _, _, _ in loaded:
        w, _ = slice_window(r_obj.temperature_data[c_ids], mode=window_mode)
        # 1) Remove static sensor offset over the 20-min window (in mK)
        centered = (w - w.mean(axis=0)) * 1e3
        # 2) Remove instantaneous common-mode bath temperature across the 12 crown sensors
        spatial_anom = centered.sub(centered.mean(axis=1), axis=0)
        # 3) Smooth fast DAQ white noise (30 s rolling mean) and bin every 15 s for crisp rendering
        smooth = spatial_anom.rolling("30s", center=True, min_periods=1).mean()
        t_Origin = smooth.index[0]
        binned = smooth.resample("15s", origin=t_Origin).mean().dropna(how="all")
        t_min_axis = (binned.index - t_Origin).total_seconds() / 60.0
        anom_grids.append((row, t_min_axis.to_numpy(), binned.to_numpy().T))  # shape: (12, N_t)

    vmax = float(np.percentile(np.concatenate([ np.abs(g[2]).ravel() for g in anom_grids ]), 98.5))
    vmax = max(0.35, round(vmax * 20.0) / 20.0)  # clean rounded symmetric bound in mK

    fig3, axes = plt.subplots(2, 2, figsize=(10.4, 6.0), sharex=True, sharey=True, constrained_layout=True)
    mesh = None
    ch_edges = np.arange(0.5, N_CROWN + 1.5, 1.0)

    for ax_h, (row, t_vals, grid) in zip(axes.ravel(), anom_grids):
        n_run = int(float(row["N_Run"]))
        dt_step = (t_vals[1] - t_vals[0]) if len(t_vals) > 1 else 0.25
        t_edges = np.concatenate([t_vals - dt_step / 2.0, [t_vals[-1] + dt_step / 2.0]])
        t_edges = np.clip(t_edges, 0.0, 20.0)
        mesh = ax_h.pcolormesh(
            t_edges, ch_edges, grid,
            cmap="RdBu_r", vmin=-vmax, vmax=vmax, shading="flat",
        )
        ax_h.set_title(f"Run {n_run}", fontsize=10.2)
        ax_h.set_yticks(range(1, N_CROWN + 1))
        ax_h.set_xlim(0, 20)

    for ax_h in axes[1, :]:
        ax_h.set_xlabel("Time in stable window  [min]")
    for ax_h in axes[:, 0]:
        ax_h.set_ylabel("Crown channel (1–12, 30°/step)")

    cbar = fig3.colorbar(mesh, ax=axes, shrink=0.92, pad=0.02)
    cbar.set_label(r"Azimuthal temperature anomaly $\delta T_i(t)$  [mK]")

    fig3.suptitle(
        f"Calibration Set {set_id} ({date_str}, LN$_2$) — Crown temperature anomaly ({win_label}, 30 s smoothing)",
        fontsize=10.8,
    )

    out_heat = OUTDIR / f"Set{set_id}_crown_spacetime_heatmap.png"
    fig3.savefig(out_heat, dpi=250)
    fig3.savefig(out_heat.with_suffix(".pdf"))
    plt.close(fig3)

    # --- Figure 4: Vigo Slide-8/9 shifted reference matrices (columns s1..s12, rows +180..-180 + s13/s14 center) ---
    rel_steps = list(range(6, -7, -1))  # +6 (+180 deg) down to -6 (-180 deg)
    row_labels = [f"{k*30:+d}°" if k != 0 else "0° (ref.)" for k in rel_steps] + ["s13 (center)", "s14 (center)"]

    def build_shifted_matrix(mat14: np.ndarray) -> np.ndarray:
        grid = np.zeros((len(row_labels), N_CROWN), dtype=float)
        for ref_idx in range(N_CROWN):
            for r_i, k in enumerate(rel_steps):
                target_idx = (ref_idx + k) % N_CROWN
                grid[r_i, ref_idx] = mat14[target_idx, ref_idx]
            grid[len(rel_steps), ref_idx] = mat14[12, ref_idx]
            grid[len(rel_steps) + 1, ref_idx] = mat14[13, ref_idx]
        return grid

    shifted_runs = [(int(float(item[0]["N_Run"])), build_shifted_matrix(item[5])) for item in loaded]
    vmax_m = max(float(g.max()) for _, g in shifted_runs)

    fig4, axes4 = plt.subplots(2, 2, figsize=(11.4, 8.6), sharex=True, sharey=True, constrained_layout=True)
    im4 = None
    for ax_m, (n_run, sgrid) in zip(axes4.ravel(), shifted_runs):
        im4 = ax_m.imshow(sgrid, cmap="viridis", vmin=0.0, vmax=vmax_m, aspect="auto")
        ax_m.axhline(len(rel_steps) - 0.5, color="white", lw=1.4)
        ax_m.set_title(f"Run {n_run}", fontsize=10.5)
        ax_m.set_xticks(range(N_CROWN))
        ax_m.set_xticklabels([f"s{i}" for i in range(1, N_CROWN + 1)], fontsize=8.5)
        ax_m.set_yticks(range(len(row_labels)))
        ax_m.set_yticklabels(row_labels, fontsize=8.2)
        for r_i in range(sgrid.shape[0]):
            for c_i in range(sgrid.shape[1]):
                val = sgrid[r_i, c_i]
                txt_col = "black" if val > 0.58 * vmax_m else "white"
                ax_m.text(c_i, r_i, f"{val:.2f}", ha="center", va="center", fontsize=6.4, color=txt_col)

    for ax_m in axes4[1, :]:
        ax_m.set_xlabel("Crown reference channel")
    for ax_m in axes4[:, 0]:
        ax_m.set_ylabel(r"Angle from reference (+ towards $s_{k+1}$)")

    cbar4 = fig4.colorbar(im4, ax=axes4, shrink=0.92, pad=0.02)
    cbar4.set_label(r"Intra-run offset standard deviation $\epsilon_{i,\mathrm{ref}}$  [mK]")
    fig4.suptitle(
        f"Calibration Set {set_id} ({date_str}, LN$_2$) — Shifted reference RMS matrices ({win_label})",
        fontsize=11.0,
    )

    out_mat = OUTDIR / f"Set{set_id}_vigo_shifted_ref_matrices.png"
    fig4.savefig(out_mat, dpi=250)
    fig4.savefig(out_mat.with_suffix(".pdf"))
    plt.close(fig4)

    print(f"Saved single-panel V plot : {out_single} (+ .pdf)")
    print(f"Saved two-panel plot      : {out_dual} (+ .pdf)")
    print(f"Saved spacetime heatmap   : {out_heat} (+ .pdf)")
    print(f"Saved shifted ref matrix  : {out_mat} (+ .pdf)")
    print(f"Saved numerical CSV       : {csv_path}")


def main():
    parser = argparse.ArgumentParser(description="RMS of pairwise RTD temperature difference vs circular crown distance.")
    parser.add_argument("--rank", action="store_true", help="Rank available LN2 calibration sets with >=4 valid runs.")
    parser.add_argument("--set", type=int, help="Calibration set number to plot (e.g. 59).")
    parser.add_argument("--ref", type=str, default="auto", help="Crown reference channel 1..12 or 'auto' (default: auto).")
    parser.add_argument("--window", choices=["last20", "20-40"], default="last20", help="Analysis window (default: last20).")
    args = parser.parse_args()

    lf_df = Logfile(str(LOGFILE_PATH)).log_file

    if args.rank:
        pd.set_option("display.width", 220)
        pd.set_option("display.max_columns", 20)
        ranked = rank_sets(lf_df, window_mode=args.window)
        print("\nTop clean sets (0 discarded sensors):")
        print(ranked[ranked["Discarded"] == 0].head(15).to_string(index=False))

    if args.set is not None:
        make_plots(lf_df, args.set, args.ref, window_mode=args.window)


if __name__ == "__main__":
    main()
