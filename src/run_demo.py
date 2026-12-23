"""Entry point for a toy illustration on synthetic data.

Run from the repository root with

    python3 src/run_demo.py

It needs only the Python 3 standard library. If matplotlib is installed it
draws the figure (Agg backend). Otherwise a small built-in PNG writer draws
the same chart, so the demo always finishes without any installs.

Inspired by Guan et al., On the Coordination of Value-Maximizing Bidders
(arXiv:2511.04993). Every number printed or saved here comes from the
seeded simulation in src/sim.py. Nothing is copied from the paper.
"""
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from sim import sweep  # noqa: E402
import png_fallback  # noqa: E402

ROOT = os.path.dirname(HERE)
OUT_DIR = os.path.join(ROOT, "results")

SIZES = [1, 2, 3, 4, 6, 8]  # coalition sizes N (toy choice)
OUTSIDE = {1: "weak outside (K=1)", 4: "strong outside (K=4)"}
STYLE = {1: 0, 4: 1}  # 0 solid filled, 1 dashed hollow
HORIZON = 20000  # auction rounds per run
REPS = 3  # seeds per (N, K) cell

TITLE = "Toy illustration on synthetic data"
SUBTITLE = ("Independent pacing bidders in one coalition, second-price auctions. "
            "Excess spend is a static counterfactual with bids held fixed.")
XLABEL = "coalition size N"
YLAB_LEFT = "colleague-set spend share"
YLAB_RIGHT = "late pacing multiplier"


def series_for(table, metric):
    """Return {K: [metric at each N]} from the sweep table."""
    return {k: [table[(n, k)][metric] for n in SIZES] for k in OUTSIDE}


def mult_ymax(table):
    top = max(v["late_mult"] for v in table.values())
    return float(max(2, math.ceil(top * 1.15)))


def plot_matplotlib(table, path):
    """Two-panel black and white figure with matplotlib (Agg backend)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ex = series_for(table, "excess_share")
    mu = series_for(table, "late_mult")
    fig, axes = plt.subplots(1, 2, figsize=(7.5, 5.0), dpi=120)
    for k, label in OUTSIDE.items():
        ls = "-" if STYLE[k] == 0 else "--"
        face = "black" if STYLE[k] == 0 else "white"
        kw = dict(color="black", linestyle=ls, marker="s",
                  markerfacecolor=face, markeredgecolor="black", label=label)
        axes[0].plot(SIZES, ex[k], **kw)
        axes[1].plot(SIZES, mu[k], **kw)
    axes[0].set_ylim(0, 1)
    axes[0].set_ylabel("share of coalition spend above outside price")
    axes[0].set_title("Prices set by colleagues", fontsize=10)
    axes[1].set_ylim(0, mult_ymax(table))
    axes[1].set_ylabel("mean bid multiplier, second half of run")
    axes[1].set_title("Pacing level under internal competition", fontsize=10)
    for ax in axes:
        ax.set_xlabel(XLABEL)
        ax.set_xticks(SIZES)
        ax.grid(True, color="0.85", linewidth=0.6)
        ax.legend(fontsize=8, frameon=False)
    fig.suptitle(TITLE + ". Independent pacing bidders in one coalition", fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(path, dpi=120)
    plt.close(fig)


def plot_builtin(table, path):
    """Same chart drawn with the standard-library PNG writer."""
    ex = series_for(table, "excess_share")
    mu = series_for(table, "late_mult")
    panels = [
        (YLAB_LEFT, [(ex[k], STYLE[k]) for k in OUTSIDE], 1.0),
        (YLAB_RIGHT, [(mu[k], STYLE[k]) for k in OUTSIDE], mult_ymax(table)),
    ]
    legend = [(OUTSIDE[k], STYLE[k]) for k in OUTSIDE]
    png_fallback.two_panel_chart(path, SIZES, panels, legend, TITLE, SUBTITLE, XLABEL)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    t0 = time.time()
    table = sweep(SIZES, list(OUTSIDE), HORIZON, REPS)
    elapsed = time.time() - t0

    print("Toy illustration on synthetic data (seeded). Not a reproduction of any paper.")
    print("%d coalition sizes x %d outside levels x %d seeds, %d rounds each, %.1f s"
          % (len(SIZES), len(OUTSIDE), REPS, HORIZON, elapsed))
    print("  N  K  win_rate  colleague_set  excess_share  late_mult  ros_ratio")
    for k in OUTSIDE:
        for n in SIZES:
            r = table[(n, k)]
            print("%3d %2d  %8.3f  %13.3f  %12.3f  %9.3f  %9.3f" % (
                n, k, r["win_rate"], r["colleague_set"], r["excess_share"],
                r["late_mult"], r["ros_ratio"]))

    fig_path = os.path.join(OUT_DIR, "figure.png")
    backend = "matplotlib"
    try:
        plot_matplotlib(table, fig_path)
    except Exception as err:  # matplotlib missing or unusable
        print("matplotlib unavailable (%s). Using built-in PNG writer." % type(err).__name__)
        backend = "builtin"
        plot_builtin(table, fig_path)

    def g(n, k, key):
        return round(table[(n, k)][key], 4)

    results = {
        "horizon": HORIZON,
        "reps": REPS,
        "excess_share_n2_k4": g(2, 4, "excess_share"),
        "excess_share_n8_k4": g(8, 4, "excess_share"),
        "colleague_set_n8_k4": g(8, 4, "colleague_set"),
        "mult_n1_k4": g(1, 4, "late_mult"),
        "mult_n8_k4": g(8, 4, "late_mult"),
        "ros_ratio_n8_k4": g(8, 4, "ros_ratio"),
        "excess_share_n8_k1": g(8, 1, "excess_share"),
        "mult_n8_k1": g(8, 1, "late_mult"),
        "figure_backend": backend,
    }
    with open(os.path.join(OUT_DIR, "results.json"), "w") as f:
        json.dump(results, f, indent=2)

    print("Key numbers (strong outside, K=4):")
    print("  share of spend above outside price, N=2: %.3f, N=8: %.3f"
          % (results["excess_share_n2_k4"], results["excess_share_n8_k4"]))
    print("  late pacing multiplier, N=1: %.3f, N=8: %.3f"
          % (results["mult_n1_k4"], results["mult_n8_k4"]))
    print("Wrote results/results.json and results/figure.png (%s)" % backend)


if __name__ == "__main__":
    main()
