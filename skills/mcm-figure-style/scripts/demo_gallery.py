"""Render a 2x3 gallery of the O-award chart patterns with SYNTHETIC data, one sheet per palette.

    python demo_gallery.py --out /tmp/mcm_gallery --profile apmcm [--palette euler]

Purpose: (1) render-check the style module after edits; (2) let the team pick a palette by eye.
The numbers are random demo data - never paste these figures into a paper.
"""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mcm_style as ms  # noqa: E402


def gallery(palette: str, profile: str, out: str) -> list[str]:
    ms.use_style(palette, profile)
    rng = np.random.default_rng(7)
    fig, axs = ms.subplots(2, 3, frac=1.0, aspect=0.62)
    C = ms.C

    # (a) observed vs predicted time series + interval band + inset zoom on a transition
    ax = axs[0, 0]
    t = np.linspace(0, 100, 400)
    y = 30 + 25 / (1 + np.exp(-(t - 45) / 4)) + rng.normal(0, 1.2, t.size)
    yh = 30 + 25 / (1 + np.exp(-(t - 46) / 4.3))
    ms.band(ax, t, yh - 2.5, yh + 2.5, label="90 % PI")
    ax.plot(t, y, color=C.baseline, lw=0.8, label="Observed")
    ax.plot(t, yh, color=C.primary, label="Predicted")
    ax.set(xlabel="Time (s)", ylabel=r"Turbidity (NTU)")
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, 1.0), handlelength=1.2, borderaxespad=0.1, fontsize=7)
    axin = ms.inset_zoom(ax, (0.60, 0.10, 0.36, 0.36), xlim=(38, 54), ylim=(33, 52))
    axin.tick_params(labelleft=False, labelbottom=False)
    axin.plot(t, y, color=C.baseline, lw=0.6)
    axin.plot(t, yh, color=C.primary, lw=1.0)
    ms.panel_label(ax, "(a)")

    # (b) model comparison bars: hero highlighted, deltas vs baseline labelled
    ax = axs[0, 1]
    names = ["Base", "M1", "M2", "M3", "Ours"]
    vals = np.array([0.61, 0.70, 0.74, 0.79, 0.88])
    bars = ax.bar(names, vals, color=ms.emphasize(5, 4, base=C.tertiary), width=0.62)
    bars[0].set_color(C.baseline)
    ms.label_bars(ax, bars, "{:.2f}")
    ms.delta_label(ax, 4, 0.88, (0.88 - 0.61) / 0.61 * 100, dy=11)
    ax.set(ylabel=r"Median $R^2$", ylim=(0, 1.12))
    ms.panel_label(ax, "(b)")

    # (c) heatmap with the palette's sequential colormap + direct value labels
    ax = axs[0, 2]
    Z = rng.random((5, 6)) ** 1.5
    im = ax.imshow(Z, cmap=ms.cmap("seq"), aspect="auto")
    for i in range(5):
        for j in range(6):
            ax.text(j, i, f"{Z[i, j]:.2f}", ha="center", va="center", fontsize=6,
                    color="white" if Z[i, j] > 0.55 else C.dark)
    ax.set_xticks(range(6), [f"$\\lambda_{j}$" for j in range(1, 7)])
    ax.set_yticks(range(5), [f"Station {i}" for i in range(1, 6)])
    ax.grid(False)
    fig.colorbar(im, ax=ax, shrink=0.85, pad=0.02)
    ms.panel_label(ax, "(c)")

    # (d) tornado sensitivity
    ax = axs[1, 0]
    ms.tornado(ax, ["Window", "Rank r", "Lag", "Discharge", "Noise"], low=[0.80, 0.84, 0.86, 0.87, 0.875],
               high=[0.90, 0.89, 0.885, 0.882, 0.879], base=0.877)
    ax.set_xlabel(r"$R^2$ under $\pm 20\%$ perturbation")
    ms.panel_label(ax, "(d)")

    # (e) named regimes + threshold line
    ax = axs[1, 1]
    x = np.linspace(0, 10, 200)
    ax.plot(x, 1 - np.exp(-0.45 * x), color=C.primary, label="Coverage")
    ax.plot(x, np.exp(-0.25 * x), color=C.accent, label="Cost")
    ms.shade_regions(ax, [(0, 3, "Under"), (3, 6.5, "Balanced"), (6.5, 10, "Over")], text_y=0.6)
    ms.ref_line(ax, 0.9, "y", "target", label_pos=0.62)
    ax.set(xlabel="Model complexity", ylabel="Normalised value", ylim=(0, 1.08))
    ax.legend(loc="lower right")
    ms.panel_label(ax, "(e)")

    # (f) predicted vs observed scatter with 1:1 line and metric box
    ax = axs[1, 2]
    obs = rng.uniform(10, 60, 150)
    pred = obs + rng.normal(0, 3.5, 150)
    ax.scatter(obs, pred, s=8, color=C.primary, alpha=0.65, edgecolor="none")
    ax.plot([8, 62], [8, 62], color=C.accent2, ls="--", lw=0.9)
    ax.text(0.04, 0.96, "RMSE = 3.4\n$R^2$ = 0.95", transform=ax.transAxes, va="top",
            fontsize=7, bbox=dict(boxstyle="round,pad=0.3", fc=C.light, ec="none"))
    ax.set(xlabel="Observed", ylabel="Predicted")
    ax.set_aspect("equal")
    ms.panel_label(ax, "(f)")

    paths = ms.save(fig, os.path.join(out, f"gallery_{palette}_{profile}"))
    return paths


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="mcm_gallery")
    ap.add_argument("--profile", default="mcm", choices=["mcm", "apmcm"])
    ap.add_argument("--palette", default=None, choices=[None, *ms.PALETTES])
    a = ap.parse_args()
    for p in ([a.palette] if a.palette else list(ms.PALETTES)):
        print(gallery(p, a.profile, a.out))
