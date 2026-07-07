#!/usr/bin/env python3
"""
Revised temporal-story figures for manuscript_draft_v4.md:
  Fig. 4  — SRR trajectory (renamed from fig4a; unchanged design)
  Fig. 5  — debt trajectory (REDESIGN: absolute ecological-debt band + export revenue over 2002-2024,
            2024 magnitude marked, pre/post-2018 boundary) -- replaces the 2024 snapshot
  Fig. 6  — efficiency trap + mechanism (NEW 2-panel; absorbs old Fig 4b decomposition bar
            and old standalone Fig 6 re-coupling):
              Panel A: indexed (2002=100) intensity DOWN vs total extraction & debt UP -- the scissors
              Panel B: within-window re-coupling index, Tozeur/Kebili foregrounded w/ bootstrap ribbons,
                       Gafsa tentative, Gabes null, slope/p/n_eff annotated
Data: data/debt_srr_series_2002_2024.csv ; re-coupling arrays from recoupling_reconciliation.md.
Style matches the rest of the set.
"""
import os
import numpy as np
import pandas as pd
import matplotlib as mpl
import matplotlib.pyplot as plt

BASE = os.path.dirname(os.path.abspath(__file__))
S = pd.read_csv(os.path.join(BASE, "..", "data", "debt_srr_series_2002_2024.csv"))

INK = "#0b0b0b"; INK2 = "#52514e"; MUTED = "#898781"; AXIS = "#c3c2b7"; GRID = "#e1e0d9"
SURFACE = "#ffffff"
BLUE = "#2a78d6"; AQUA = "#1baf7a"; YELLOW = "#eda100"; RED = "#e34948"
VIOLET = "#4a3aa7"; GREEN = "#008300"; ORANGE = "#eb6834"; INKDEBT = "#184f95"

mpl.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["DejaVu Sans", "Segoe UI", "Arial"],
    "font.size": 8.5, "axes.edgecolor": AXIS, "axes.linewidth": 0.8,
    "axes.titlesize": 9.5, "axes.titleweight": "bold", "axes.titlecolor": INK,
    "axes.labelsize": 8.5, "axes.labelcolor": INK2,
    "xtick.color": MUTED, "ytick.color": MUTED, "xtick.labelsize": 7.5, "ytick.labelsize": 7.5,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True,
    "axes.facecolor": SURFACE, "figure.facecolor": SURFACE, "legend.frameon": False,
    "legend.fontsize": 7.2, "savefig.facecolor": SURFACE, "savefig.bbox": "tight", "savefig.dpi": 300,
})
SINGLE = 3.35; WIDE = 6.9


def despine(ax):
    for s in ("top", "right"):
        if s in ax.spines:
            ax.spines[s].set_visible(False)


def postmark(ax, ytop):
    ax.axvline(2017.5, color=MUTED, lw=1.0, ls=(0, (2, 2)), zorder=3)
    ax.text(2017.35, ytop, "reconstructed →", ha="right", va="top", fontsize=6.2, color=MUTED, style="italic")
    ax.text(2017.65, ytop, "← directly observed", ha="left", va="top", fontsize=6.2, color=MUTED, style="italic")


# =============================================================================
# FIG 4 — SRR trajectory (unchanged design, renamed)
# =============================================================================
def fig4():
    yr = S.year.values
    lo = np.minimum(S.srr_floor, S.srr_upper); hi = np.maximum(S.srr_floor, S.srr_upper)
    cen = S.srr_central.values
    fig, ax = plt.subplots(figsize=(WIDE, 3.4))
    ax.fill_between(yr, lo, hi, color=BLUE, alpha=0.15, lw=0, label="SRR band (price × efficiency range)")
    ax.plot(yr, cen, color=BLUE, lw=2.2, zorder=5, label="central SRR")
    ax.axhline(1.0, color=RED, lw=1.1, ls=(0, (4, 2)), zorder=3)
    ax.text(2002.1, 1.05, "SRR = 1  (debt = revenue)", color=RED, fontsize=6.8, va="bottom")
    postmark(ax, hi.max() * 0.98)
    # R1: consumptive-basis central SRR stays ~1.7-2.2 (debt ~half of revenue); the LEVEL,
    # not a below-1 trend, is the finding. Annotate the stable level, not a decline.
    ax.annotate("central SRR $\\approx$ 2 throughout\n(consumptive debt $\\approx$ half of revenue;\nfalls toward 1 on the gross upper reference)",
                xy=(2016, cen[S.year == 2016].item()), xytext=(2004.5, 3.4),
                fontsize=6.6, color=INK, style="italic",
                arrowprops=dict(arrowstyle="->", color=MUTED, lw=0.8))
    ax.set_xlim(2002, 2024.3); ax.set_ylim(0, hi.max() * 1.05)
    ax.set_xticks([2002, 2006, 2010, 2014, 2018, 2022])
    ax.set_ylabel("Sovereign Return Ratio\n(export revenue ÷ consumptive water debt)"); ax.set_xlabel("Year")
    ax.set_title("Sovereign Return Ratio, 2002–2024\nrevenue per unit of consumptive mined-water debt", pad=6)
    ax.legend(loc="upper right", bbox_to_anchor=(0.995, 0.99))
    despine(ax)
    for e in ("pdf", "png"):
        fig.savefig(os.path.join(BASE, f"fig4_srr_trajectory.{e}"))
    plt.close(fig); print("wrote fig4_srr_trajectory")


# =============================================================================
# FIG 5 — debt trajectory (REDESIGN: absolute debt band + revenue, 2024 marked)
# =============================================================================
def fig5():
    yr = S.year.values
    # R1: primary band is the CONSUMPTIVE debt (floor/central/upper across the price range).
    dfl, dce, dup = S.debt_floor.values, S.debt_central.values, S.debt_upper.values
    grc = S.debt_gross_central.values   # gross central = labelled UPPER REFERENCE
    rev = S.rev_musd_2024.values
    fig, ax = plt.subplots(figsize=(WIDE, 3.7))
    # consumptive debt band floor..upper (price range)
    ax.fill_between(yr, dfl, dup, color=INKDEBT, alpha=0.13, lw=0, zorder=2,
                    label="consumptive-debt band (price range)")
    ax.plot(yr, dce, color=INKDEBT, lw=2.2, zorder=5, label="central debt (consumptive $\\times$ \\$0.70)")
    ax.plot(yr, dfl, color=INKDEBT, lw=0.8, ls=(0, (1, 1.5)), alpha=0.7, zorder=4)
    ax.plot(yr, dup, color=INKDEBT, lw=0.8, ls=(0, (4, 2)), alpha=0.7, zorder=4)
    # gross central as a distinct, clearly-labelled upper reference line
    ax.plot(yr, grc, color=ORANGE, lw=1.3, ls=(0, (5, 2)), zorder=5,
            label="gross upper reference (÷$\\beta$; incl. return flow)")
    # export revenue reference line (same units: $M constant-2024)
    ax.plot(yr, rev, color=RED, lw=1.8, zorder=6, label="export revenue")
    postmark(ax, grc.max() * 0.98)
    # 2024 marked slice (consumptive band)
    ax.plot([2024, 2024], [dfl[-1], dup[-1]], color=INK, lw=1.0, zorder=7)
    ax.scatter([2024], [dce[-1]], s=45, color=INKDEBT, edgecolor="white", linewidth=1.1, zorder=8)
    _f, _c, _u = dfl[-1], dce[-1], dup[-1]
    _pf, _pc, _pu = 100*_f/rev[-1], 100*_c/rev[-1], 100*_u/rev[-1]
    ax.annotate(f"2024 consumptive debt\n${_f:.0f} M – ${_c:.0f} M – ${_u:.0f} M\n"
                f"(≈{_pf:.0f}% – {_pc:.0f}% – {_pu:.0f}% of revenue)",
                xy=(2024, dce[-1]), xytext=(2011.6, grc.max() * 0.72),
                fontsize=6.4, color=INK, style="italic",
                arrowprops=dict(arrowstyle="->", color=MUTED, lw=0.8))
    ax.set_xlim(2002, 2024.6); ax.set_ylim(0, max(grc.max(), rev.max()) * 1.08)
    ax.set_xticks([2002, 2006, 2010, 2014, 2018, 2022])
    ax.set_ylabel("Constant-2024 US$ million"); ax.set_xlabel("Year")
    ax.set_title("Fossil-water debt is large relative to export revenue, 2002–2024\ncentral (consumptive) debt $\\approx$ half of revenue; gross reference approaches it", pad=6)
    ax.legend(loc="upper left", bbox_to_anchor=(0.005, 0.99), ncol=1, fontsize=6.4)
    despine(ax)
    for e in ("pdf", "png"):
        fig.savefig(os.path.join(BASE, f"fig5_debt_trajectory.{e}"))
    plt.close(fig); print("wrote fig5_debt_trajectory")


# =============================================================================
# FIG 6 — efficiency trap (Panel A) + re-coupling mechanism (Panel B)
# =============================================================================
def fig6():
    yr = S.year.values
    idx = lambda a: 100.0 * a / a[0]
    intensity = idx(S.cons_m3_per_t.values)      # consumptive water per tonne (falls)
    scale = idx(S.exp_t.values)                   # exported tonnage (rises)
    debt = idx(S.debt_central.values)             # total consumptive debt (rises)
    # Δln channels from the plotted consumptive series (basis-invariant: the log-ratio is the
    # same for consumptive or gross since a constant beta cancels). Footnote can't drift.
    _r0, _r1 = S.rev_musd_2024.values[0], S.rev_musd_2024.values[-1]
    _i0, _i1 = S.cons_m3_per_t.values[0], S.cons_m3_per_t.values[-1]
    _t0, _t1 = S.exp_t.values[0], S.exp_t.values[-1]
    _dr, _di, _ds = np.log(_r1/_r0), np.log(_i1/_i0), np.log(_t1/_t0)
    _dsrr = _dr - (_di + _ds)

    cy = np.array([2006.5, 2007.5, 2008.5, 2009.5, 2010.5, 2011.5, 2012.5,
                   2013.5, 2014.5, 2015.5, 2016.5, 2017.5, 2018.5, 2019.5])
    WW = {
        "Tozeur": dict(pt=[.282,.004,.098,.019,.019,.030,.035,.037,.116,.236,.375,.531,.595,.639],
                       lo=[.020,.013,.013,.012,.010,.011,.010,.010,.014,.018,.041,.053,.080,.098],
                       hi=[.807,.844,.825,.896,.867,.923,.894,.866,.884,.930,.925,.943,.933,.962],
                       c=BLUE, slope="+0.042", p="0.002", neff="≈3", status="survives"),
        "Kebili": dict(pt=[.018,.094,.221,.313,.293,.225,.284,.393,.182,.212,.498,.427,.507,.743],
                       lo=[.010,.008,.011,.020,.019,.011,.026,.029,.015,.020,.030,.023,.021,.140],
                       hi=[.805,.838,.880,.889,.890,.872,.918,.911,.855,.849,.934,.892,.906,.951],
                       c=AQUA, slope="+0.037", p="<0.001", neff="≈9", status="survives"),
        "Gafsa": dict(pt=[.151,.244,.364,.331,.342,.314,.396,.555,.598,.462,.650,.225,.440,.460],
                      c=YELLOW, slope="+0.019", p="0.002", neff="≈13", status="tentative"),
        "Gabes": dict(pt=[.463,.426,.325,.331,.268,.282,.235,.206,.128,.171,.292,.204,.340,.342],
                      c=RED, slope="−0.011", p="0.12", neff="≈4", status="null"),
    }
    fig, (axA, axB) = plt.subplots(2, 1, figsize=(WIDE, 6.4), height_ratios=[1, 1.05])

    # ---- Panel A: the trap ----
    axA.axhline(100, color=AXIS, lw=1.0, zorder=2)
    axA.plot(yr, scale, color=ORANGE, lw=2.0, zorder=5)
    axA.plot(yr, debt, color=INKDEBT, lw=2.4, zorder=6)
    axA.plot(yr, intensity, color=BLUE, lw=2.4, zorder=6)
    # direct labels
    axA.text(2024.3, scale[-1], "exported tonnage", color=ORANGE, fontsize=7.0, va="center", weight="bold")
    axA.text(2024.3, debt[-1], "total fossil-water debt", color=INKDEBT, fontsize=7.0, va="center", weight="bold")
    axA.text(2024.3, intensity[-1], "water per tonne", color=BLUE, fontsize=7.0, va="center", weight="bold")
    postmark(axA, scale.max() * 0.98)
    axA.annotate("“progress”:\nless water per tonne", xy=(2013, intensity[S.year == 2013].item()),
                 xytext=(2002.4, 62), fontsize=6.6, color=BLUE, style="italic", va="center",
                 arrowprops=dict(arrowstyle="->", color=BLUE, lw=0.8,
                                 connectionstyle="arc3,rad=-0.2"))
    axA.annotate("the reality:\nmore water mined,\nmore debt accrued",
                 xy=(2019, debt[S.year == 2019].item()), xytext=(2009.5, 320),
                 fontsize=6.6, color=INKDEBT, style="italic", ha="center",
                 arrowprops=dict(arrowstyle="->", color=INKDEBT, lw=0.8,
                                 connectionstyle="arc3,rad=0.2"))
    axA.set_xlim(2002, 2024.2 + 3.5); axA.set_ylim(40, scale.max() * 1.06)
    axA.set_xticks([2002, 2006, 2010, 2014, 2018, 2022])
    axA.set_ylabel("Index (2002 = 100)")
    axA.set_title("(a) Relative decoupling: per-tonne water falls while total extraction and debt climb", pad=5)
    axA.text(0.005, -0.30, f"Δln SRR decomposition (2002→2024): revenue {_dr:+.3f}, intensity {_di:+.3f}, "
             f"scale {_ds:+.3f} → Δln SRR {_dsrr:+.3f}.",
             transform=axA.transAxes, fontsize=5.9, color=MUTED, style="italic")
    despine(axA)

    # ---- Panel B: the mechanism (re-coupling) ----
    for g in ("Gabes", "Gafsa"):  # background first
        d = WW[g]
        axB.plot(cy, d["pt"], color=d["c"], lw=1.2, alpha=0.55, ls=(0, (4, 2)), zorder=3,
                 marker="o", markersize=2, markeredgecolor="white", markeredgewidth=0.4)
    for g in ("Tozeur", "Kebili"):  # foreground survivors w/ ribbons
        d = WW[g]
        axB.fill_between(cy, d["lo"], d["hi"], color=d["c"], alpha=0.12, lw=0, zorder=2)
        axB.plot(cy, d["pt"], color=d["c"], lw=2.2, zorder=5, marker="o", markersize=3,
                 markeredgecolor="white", markeredgewidth=0.5)
    # labels at series ends
    ends = {"Tozeur": (0.639, "Tozeur — survives", BLUE, "bold"),
            "Kebili": (0.743, "Kébili — survives", AQUA, "bold"),
            "Gafsa": (0.460, "Gafsa — tentative", YELLOW, "normal"),
            "Gabes": (0.342, "Gabès — null", RED, "normal")}
    for g, (yv, lab, col, wt) in ends.items():
        axB.text(2019.7, yv, lab, color=col, fontsize=6.6, va="center", weight=wt)
    # slope/p/n_eff annotations for survivors
    axB.text(2006.6, 0.92, "Tozeur  +0.042 yr⁻¹, p=0.002, n_eff≈3 (spec-invariant)\nKébili  +0.037 yr⁻¹, p<0.001, n_eff≈9 (full-window p≈0.07)",
             fontsize=6.0, color=INK2, va="top")
    axB.set_xlim(2006, 2021.6); axB.set_ylim(0, 1.0)
    axB.set_xticks([2008, 2012, 2016, 2020])
    axB.set_ylabel("|r|(VPD, yield/ha)"); axB.set_xlabel("Window-centre year")
    axB.set_title("(b) Supporting diagnostic: yield sensitivity to atmospheric demand rises in the main oasis governorates", pad=5)
    axB.text(0.005, -0.24, "Within-window detrending; shaded = per-window bootstrap 95% band (survivors). "
             "Wide ribbons: the trend, not any single window, carries the signal.",
             transform=axB.transAxes, fontsize=5.9, color=MUTED, style="italic")
    despine(axB)

    fig.tight_layout(h_pad=2.4)
    for e in ("pdf", "png"):
        fig.savefig(os.path.join(BASE, f"fig6_efficiency_trap.{e}"))
    plt.close(fig); print("wrote fig6_efficiency_trap")


if __name__ == "__main__":
    fig4(); fig5(); fig6()
    print("done.")
