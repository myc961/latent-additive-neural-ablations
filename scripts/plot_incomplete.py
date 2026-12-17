"""Show only the epochs recorded before two runs were suspended."""
import csv
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parents[1]
runs = defaultdict(lambda: defaultdict(list))
with (ROOT/"data/incomplete-training.csv").open(encoding="utf-8-sig") as handle:
    for row in csv.DictReader(handle):
        runs[row["model"]][row["unit"], row["seed"]].append(row)
assert {k:len(r) for k,r in runs.items()} == {"DCDA":5, "Self":4, "Shuffle":5, "OptFusion":13}
ink, tc, vc = "#173B51", "#0C817E", "#C25A30"
fig, axes = plt.subplots(2, 2, figsize=(10, 6.3))
fig.subplots_adjust(top=.79, bottom=.135, left=.092, right=.96, hspace=.53, wspace=.21)
fig.text(.068,.939,"GSE90063   /   Incomplete training logs", color=ink, weight="bold", size=18)
fig.text(.068,.891,"27 observed histories. Each line ends at the last recorded epoch.",size=10,color=ink)
labels = [("OptFusion","Zero   ·   OptFusion"), ("DCDA","Full   ·   DCDA"),
          ("Shuffle","Full   ·   Shuffled edges"), ("Self","Full   ·   Self-loops")]
for ax,(model,name) in zip(axes.flat, labels):
    traces = runs[model]
    ax.set_title(f"{name}    ({len(traces)}/36)",loc="left",weight="bold",color=ink,size=11,pad=8)
    for rows in traces.values():
        epochs = [int(r["epoch"]) for r in rows]
        assert epochs == list(range(1, len(epochs)+1))
        for name,color in [("train_mse",tc),("val_mse",vc)]:
            ax.plot(epochs, [float(r[name]) for r in rows],lw=1,alpha=.62,c=color)
        best = int(rows[-1]["selected"])
        if best in epochs:
            ax.scatter([best],[float(rows[best-1]["val_mse"])],s=12,ec="white",linewidth=.4,fc=vc,zorder=5)
    ax.spines[["top","right"]].set_visible(False)
    for s in ("bottom","left"):
        ax.spines[s].set_color("#B7C8D2")
    ax.grid(axis="y",color="#DAE5E8",linewidth=.7)
    ax.tick_params(colors=ink, labelsize=8)
    ax.set_ylabel("MSE",color=ink,size=9)
    ax.set_xlabel("Epoch",color=ink,size=9)
    ax.set_xlim(left=0)
fig.legend(handles=[Line2D([0],[0],color=tc,label="Training"),
                    Line2D([0],[0],color=vc,label="Validation"),
                    Line2D([0],[0],ls="",marker="o",ms=5,color=vc,label="Selected epoch")],
           loc="upper right",bbox_to_anchor=(.973,.932),frameon=False,ncol=3,fontsize=9,labelcolor=ink)
fig.text(.068,.022,"Logs are provided for inspection only. Neither unfinished series contributes to the test ranking.",
         size=9,color=ink)
(ROOT/"gallery").mkdir(exist_ok=True)
fig.savefig(ROOT/"gallery/incomplete.png",dpi=160,facecolor="white")
plt.close(fig)
