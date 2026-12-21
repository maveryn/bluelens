"""Regenerate the quantitative table and vector figures from the BlueLens v0.1.0 public index."""
from collections import Counter
from pathlib import Path
import argparse
import hashlib
import json
import os
import urllib.request

os.environ.setdefault("SOURCE_DATE_EPOCH", "1704067200")
import matplotlib as mpl
mpl.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.patches import Patch
from matplotlib.colors import ListedColormap

ROOT = Path(__file__).resolve().parent
REV = "7f847ff02031cf3a0196d92fce23808ca722300d"
URL = f"https://huggingface.co/datasets/maveryn/bluelens-explorer/resolve/{REV}/v4/index.json"
DIGEST = "e5c9c19cdf6f598e84c56d8cb7be1db8502cdaa0bb0ec347332bb5b58c3b213b"
TEAL, GOLD, GREY = "#07695e", "#da852f", "#e0e6ec"
mpl.rcParams.update({"font.size": 8.5, "pdf.fonttype": 42, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.spines.left": False,
                     "axes.spines.bottom": False, "text.color": "#17283a",
                     "xtick.color": "#17283a", "ytick.color": "#17283a"})


def write_figure(fig, name):
    path = ROOT / "figures" / (name + ".pdf")
    path.parent.mkdir(exist_ok=True)
    fig.savefig(path)
    plt.close(fig)
    print(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("index", type=Path, nargs="?", help="local copy of the pinned index")
    parser.add_argument("--ledger", type=Path, help="optional criterion ledger for joint outcomes")
    args = parser.parse_args()
    raw = args.index.read_bytes() if args.index else urllib.request.urlopen(URL, timeout=45).read()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Unexpected index. Check the release before regenerating.")
    data = json.loads(raw)
    tasks, models = data["tasks"], data["models"]
    assert [t["id"] for t in tasks] == [f"I{i:02}" for i in range(1, 51)]
    assert len(models) == 10 and all(t["runs"].keys() == models.keys() for t in tasks)
    runs = [r for t in tasks for r in t["runs"].values()]
    assert all(not r["full"] or r["strict"] for r in runs)
    assert all(not r["strict"] or (r["complete"] and all(r["executed"].values())) for r in runs)
    stats = {}
    for m in models:
        rs = [t["runs"][m] for t in tasks]
        stats[m] = ([sum(r[k] for r in rs) for k in ("strict", "full", "complete")] +
                    [sum(r["executed"].get(k, False) for r in rs)
                     for k in ("queue", "response", "detection")])
    best = list(map(max, zip(*stats.values())))
    rows = []
    for m, values in stats.items():
        cells = [models[m]]
        for j, value in enumerate(values):
            x = str(value) + (rf" ({value * 2}\%)" if j == 0 else "")
            cells.append(r"\textbf{" + x + "}" if value == best[j] else x)
        rows.append(" & ".join(cells) + r" \\")
    (ROOT / "results.tex").write_text("\n".join(rows) + "\n\\bottomrule\n")
    print(ROOT / "results.tex", stats)
    print("Strict, full, complete, report, calls", [sum(r[k] for r in runs)
          for k in ("strict", "full", "complete", "report", "calls")])
    print("Failures", Counter(r["first"] if r["complete"] else "missing"
                              for r in runs if not r["strict"]))
    for group in ("", "Response", "Sigma"):
        subset = [r for t in tasks if t["after"] == group for r in t["runs"].values()]
        print(group or "Report", sum(r["strict"] for r in subset), len(subset))
    print("Rule outcomes", Counter(r["rule"] for r in runs if r["rule"]))
    print("Rule misses by coverage and false alerts", Counter(
          ("none" if not c["tp"] else "partial" if c["fn"] else "all", bool(c["fp"]))
          for r in runs if r["rule"] == "missed" for c in [r["counts"]]))
    print("No passes", [t["id"] for t in tasks if not any(r["strict"] for r in t["runs"].values())])

    from joint import joint
    joint(tasks, args.ledger or ROOT / "categories.csv", regenerate=bool(args.ledger))

    groups = ["queue", "response", "detection"]
    labels = ["Queue priority", "Intervention", "Detection rule"]
    fig, ax = plt.subplots(figsize=(6.48, 1.32))
    fig.subplots_adjust(left=.182, right=.994, top=.955, bottom=.30)
    for i, k in enumerate(groups):
        subset = [r for r in runs if k in r["executed"]]
        n = len(subset)
        hit = sum(r["executed"][k] for r in subset)
        solved = sum(r["strict"] for r in subset)
        print(k, n, hit, solved)
        start = 0
        for v, color in zip((solved, hit-solved, n-hit), (TEAL, GOLD, GREY)):
            ax.barh(i, v/n, left=start, color=color, height=.8)
            ax.text(start+v/(2*n), i, str(v), ha="center", va="center",
                    color="white" if color==TEAL else "#142535", weight="bold")
            start += v/n
    ax.set(xlim=(0, 1), yticks=range(3), yticklabels=labels, xticks=[])
    ax.invert_yaxis()
    ax.tick_params(length=0)
    ax.legend(handles=[Patch(color=c, label=t) for c,t in zip((TEAL,GOLD,GREY),
              ("Case passed", "Check passed, case failed", "Check failed or missing"))],
              frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(.415,-.07),
              handlelength=1.1, columnspacing=1.3)
    write_figure(fig,"components")

    order = [t for g in ("", "Response", "Sigma") for t in tasks if t["after"]==g]
    mat = [[2 if r["strict"] else int(not r["complete"]) for t in order
            for r in [t["runs"][m]]] for m in models]
    fig, ax = plt.subplots(figsize=(6.48, 2.48))
    fig.subplots_adjust(left=.232, right=.991, top=.88, bottom=.27)
    ax.imshow(mat, cmap=ListedColormap([GREY, GOLD, TEAL]), interpolation="nearest", aspect="auto")
    for x in range(1,50):
        ax.axvline(x-.5, color="white", lw=2.1 if x in (26,38) else .42)
    for y in range(1,10):
        ax.axhline(y-.5, color="white", lw=.85)
    for x, heading in zip([12.5,31.5,43.5], ["Report", "Intervention", "Detection"]):
        ax.text(x,-1.1,heading,ha="center",va="bottom",weight="bold")
    ax.set_yticks(range(10), list(models.values()), fontsize=7.8)
    ax.set_xticks(range(50), [t["id"][1:] for t in order], rotation=90, fontsize=6.7)
    ax.tick_params(length=0, pad=2)
    ax.legend(handles=[Patch(color=c,label=t) for c,t in zip((TEAL,GREY,GOLD),
              ("Strict pass", "Complete, failed", "Incomplete"))], frameon=False,
              loc="upper center",ncol=3, bbox_to_anchor=(.39,-.167),handlelength=1.1)
    write_figure(fig,"cases")


if __name__ == "__main__":
    main()
