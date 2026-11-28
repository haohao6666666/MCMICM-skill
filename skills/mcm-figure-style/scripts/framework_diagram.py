"""Banded "Our Work" framework figure (the page-3/4 roadmap every O-award paper has).

    python framework_diagram.py spec.json figures/fig_framework [--palette euler --profile apmcm]
    python framework_diagram.py --example > spec.json      # print an example spec to edit

Layout (top -> bottom) mirrors the 2025 Euler-award paper: one horizontal BAND per stage
(e.g. Data -> Tasks -> Validation/Output), a rotated band label on the left, rounded BOXES inside
each band with a bold coloured title and 1-4 short items. Bands are linked by down-arrows,
boxes inside a band can be linked by chevrons ("links"). Text is 7.5-8.5 pt at final size.

Spec keys
  bands: list of {label, tone: primary|accent|secondary|neutral, boxes: [{title, items:[...]}, ...]}
  links: optional [[box_title_a, box_title_b], ...]   (same band -> chevron, other band -> arrow)
  frac / aspect: optional size controls (share of text width; height/width)
Keep every item <= 4 words: this is a map, not a paragraph.
"""
import argparse
import json
import os
import sys

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mcm_style as ms  # noqa: E402

EXAMPLE = {
    "frac": 1.0,
    "bands": [
        {"label": "Data", "tone": "secondary", "boxes": [
            {"title": "Raw signals", "items": ["Sensor logs (15 min)", "Rainfall / discharge", "Land-use maps"]},
            {"title": "Preprocessing", "items": ["Outlier screening", "Time alignment", "Unit harmonisation"]}]},
        {"label": "Models", "tone": "accent", "boxes": [
            {"title": "Task 1", "items": ["Advection model", "Parameter fitting"]},
            {"title": "Task 2", "items": ["Travel-time estimation", "Seasonal relation"]},
            {"title": "Task 3", "items": ["Early-warning rule", "Threshold design"]}]},
        {"label": "Checks", "tone": "primary", "boxes": [
            {"title": "Validation", "items": ["Leave-one-station-out", "Conformal intervals"]},
            {"title": "Sensitivity", "items": ["Window / lag / threshold", "Noise injection"]}]},
    ],
    "links": [["Task 1", "Task 2"], ["Task 2", "Task 3"]],
}


def _tones():
    C = ms.C
    return {
        "primary": (C.light, C.primary, C.dark),
        "accent": (C.light_accent, C.accent, C.accent2),
        "secondary": ("#EFEDF6" if C.palette.name == "euler" else "#EEF2F5", C.secondary, C.dark),
        "neutral": ("#F2F2F2", C.baseline, "#333333"),
    }


def draw(spec: dict, out_no_ext: str, palette: str = "euler", profile: str = "mcm"):
    ms.use_style(palette, profile)
    tones = _tones()
    bands = spec["bands"]
    W = ms.textwidth(profile) * spec.get("frac", 1.0)
    # height grows with the tallest box of each band
    rows = [max(len(b["items"]) for b in band["boxes"]) for band in bands]
    band_h = [0.47 + 0.15 * r for r in rows]          # inches
    gap = 0.22
    H = sum(band_h) + gap * (len(bands) - 1) + 0.05
    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")

    centers = {}
    y_top = H - 0.02
    label_w = 0.32
    for bi, band in enumerate(bands):
        h = band_h[bi]
        y0 = y_top - h
        fill, edge, txt = tones.get(band.get("tone", "primary"), tones["primary"])
        ax.add_patch(FancyBboxPatch((0.02, y0), W - 0.04, h, boxstyle="round,pad=0,rounding_size=0.08",
                                    fc=fill, ec=edge, lw=0.8, alpha=0.55))
        ax.text(0.02 + label_w / 2, y0 + h / 2, band["label"], rotation=90, ha="center", va="center",
                fontsize=8.5, fontweight="bold", color=txt)
        n = len(band["boxes"])
        inner_x0, inner_w = 0.02 + label_w, W - 0.06 - label_w
        bgap = 0.14
        bw = (inner_w - bgap * (n + 1)) / n
        for k, box in enumerate(band["boxes"]):
            bx = inner_x0 + bgap + k * (bw + bgap)
            by, bh = y0 + 0.07, h - 0.14
            ax.add_patch(FancyBboxPatch((bx, by), bw, bh, boxstyle="round,pad=0,rounding_size=0.06",
                                        fc="white", ec=edge, lw=0.7))
            ax.text(bx + bw / 2, by + bh - 0.07, box["title"], ha="center", va="top", fontsize=8.5,
                    fontweight="bold", color=txt)
            for j, it in enumerate(box["items"]):
                ax.text(bx + 0.08, by + bh - 0.27 - 0.15 * j, "\u2022  " + it, ha="left", va="top",
                        fontsize=7.5, color="#333333")
            centers[box["title"]] = (bx, by, bw, bh, bi)
        if bi < len(bands) - 1:
            ax.add_patch(FancyArrowPatch((W / 2, y0 - 0.01), (W / 2, y0 - gap + 0.01), arrowstyle="-|>",
                                         mutation_scale=10, lw=1.2, color=ms.C.dark))
        y_top = y0 - gap

    for a, b in spec.get("links", []):
        if a not in centers or b not in centers:
            raise KeyError(f"link {a!r}->{b!r}: box title not found")
        ax0, ay0, aw, ah, abi = centers[a]
        bx0, by0, bw_, bh_, bbi = centers[b]
        if abi == bbi:   # chevron between neighbours in the same band
            p0, p1 = (ax0 + aw + 0.01, ay0 + ah / 2), (bx0 - 0.01, by0 + bh_ / 2)
        else:
            p0, p1 = (ax0 + aw / 2, ay0), (bx0 + bw_ / 2, by0 + bh_)
        ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=9, lw=1.0, color=ms.C.accent2))
    return ms.save(fig, out_no_ext)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("spec", nargs="?")
    ap.add_argument("out", nargs="?", default="fig_framework")
    ap.add_argument("--palette", default="euler", choices=list(ms.PALETTES))
    ap.add_argument("--profile", default="mcm", choices=["mcm", "apmcm"])
    ap.add_argument("--example", action="store_true", help="print an example spec and exit")
    a = ap.parse_args()
    if a.example or not a.spec:
        print(json.dumps(EXAMPLE, indent=2))
        sys.exit(0)
    with open(a.spec, encoding="utf-8") as f:
        print(draw(json.load(f), a.out, a.palette, a.profile))
