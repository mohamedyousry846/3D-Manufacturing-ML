"""Comparison of prediction tasks plus an out-of-fold calibration plot."""
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D


def comparison(scores, predictions, label, path):
    ink, sea, rust = "#162f43", "#007669", "#ba4d1f"
    fig, (left, right) = plt.subplots(1, 2, figsize=(12, 5.6), width_ratios=(1.34, 1))
    fig.subplots_adjust(left=.18, right=.97, top=.73, bottom=.22, wspace=.34)
    fig.text(.035, .915, "How does the holdout change prediction error?",
             fontsize=18, color=ink, weight="bold")
    fig.text(.035, .847, f"{label}  /  {predictions.specimen.nunique()} specimens  /  force in newtons",
             fontsize=11, color="#465d72")
    matrix = scores.pivot(index="model", columns="split", values="MAE_N").sort_values("Geometry")
    for i, (name, row) in enumerate(matrix.iterrows()):
        left.plot([row.Specimen, row.Geometry], [i, i], lw=3, color="#c6d1d8", zorder=1)
        for key, color, marker in [("Specimen", sea, "o"), ("Geometry", rust, "D")]:
            left.scatter(row[key], i, color=color, s=54, zorder=2, marker=marker)
    left.set_yticks(range(len(matrix)), matrix.index)
    left.set_ylim(len(matrix)-.45, -.55)
    left.set_xlim(0, max(.1, matrix.max().max() * 1.1))
    left.set_title("Mean absolute error  ·  lower is better", loc="left", fontsize=12, weight="bold")
    left.set_xlabel("Held-out MAE (N)")
    best = matrix.index[0]
    points = predictions[(predictions.model == best) & (predictions.split == "Geometry")]
    bounds = points[["actual_N", "predicted_N"]].to_numpy()
    lo, hi = bounds.min()-0.5, bounds.max()+0.5
    right.plot([lo, hi], [lo, hi], ls="--", color=ink, lw=1.2)
    right.scatter(points.actual_N, points.predicted_N, color=rust, s=36, alpha=.72, edgecolor="white")
    right.set(xlim=(lo, hi), ylim=(lo, hi), xlabel="Observed (N)", ylabel="Predicted (N)")
    right.set_title(f"Geometry  ·  {best}", loc="left", fontsize=12, weight="bold")
    for ax in (left, right):
        ax.set_axisbelow(True)
        ax.grid(axis="x" if ax == left else "both", color="#e2e8ec")
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=6, colors=ink)
        ax.title.set_color(ink)
    fig.legend(handles=[Line2D([], [], marker=m, color=c, ls=l, label=t) for m,c,l,t in
                       [("o",sea,"","Hold out one specimen"), ("D",rust,"","Hold out one geometry"),
                        ("",ink,"--","Perfect agreement")]],
               loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(.5,.025))
    fig.savefig(path, dpi=160, facecolor="white")
    plt.close(fig)
