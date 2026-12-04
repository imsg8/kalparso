"""Human-test-set figures (v2) of the paper. Reads results/report.json, results/stress/*.json and the prediction files.
Run results/report.py first. fig_accuracy_latency also reads the manuscript's figures/tab_cpu.tex from OUT.
Usage: python results/figures/make_figures_v2.py [OUT_DIR] [figure names...]   (default OUT_DIR: ~/Desktop/kalparso-manuscript/figures)"""
import glob, json, os, statistics, sys
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/Desktop/kalparso-manuscript/figures")
sys.path.insert(0, HERE)
from plot_style import set_plot_style, COLORS, FULL_WIDTH, HALF_WIDTH, label_bars

set_plot_style()
REP = json.load(open(f"{ROOT}/results/report.json"))
ROWS = {r["name"]: r for r in REP["rows"]}
STRESS = REP.get("stress", {})


def ours_best():
    c = [r for r in REP["rows"] if r["kind"] == "ours"]
    return max(c, key=lambda r: r["dt"]) if c else None


def fig_params():
    """Accuracy vs parameter count (log): untrained LLMs at 0.8-33B against the 0.24B encoder.
    Drawn at the width it is shown in the manuscript (0.75 textwidth), so text is not scaled up."""
    fig, ax = plt.subplots(figsize=(4.7, 2.75), layout="constrained")
    pts = {}
    for r in REP["rows"]:
        if r["kind"] != "llm" or r.get("mode") not in ("few", "few2", "spans"): continue
        mk = {"few": "o", "few2": "s", "spans": "^"}[r["mode"]]
        col = COLORS["orange"] if r["mode"] != "spans" else COLORS["purple"]
        ax.scatter(r["params"], r["dt"], marker=mk, s=16, color=col, alpha=0.9, zorder=3, linewidths=0)
        pts.setdefault(r["tag"], []).append(r)
    # one name per model: (which point: max or min accuracy, offset in points, alignment)
    place = {"qwen3.5_0.8b": (max, (5, 0), "left"), "qwen3.5_4b": (max, (-5, 0), "right"),
             "llama3.1_8b": (max, (-5, 3), "right"), "qwen3_8b": (max, (-5, -4), "right"),
             "gemma3_12b": (max, (0, -8), "center"), "gpt-oss_20b": (max, (0, -8), "center"),
             "gemma4_26b": (max, (-5, 1), "right"), "gemma3_27b": (min, (5, -1), "left"),
             "qwen3_30b-a3b": (min, (0, -8), "center"), "qwen3_32b": (max, (0, 7), "center")}
    for t, rs in pts.items():
        pick, o, ha = place.get(t, (max, (4, 0), "left"))
        r = pick(rs, key=lambda x: x["dt"])
        ax.annotate(t.replace("_", ":"), (r["params"], r["dt"]), fontsize=5.5, xytext=o, textcoords="offset points",
                    ha=ha, va="center", color="#333333")
    b = ours_best()
    if b:
        ax.errorbar(b["params"], b["dt"], yerr=b["dt_sd"], marker="*", ms=9, color=COLORS["blue"], zorder=4, capsize=2)
        ax.annotate("KalParso (ours)", (b["params"], b["dt"]), fontsize=6.5, xytext=(6, -9), textcoords="offset points",
                    color=COLORS["blue"], weight="bold")
    if "Rules v2" in ROWS:
        ax.axhline(ROWS["Rules v2"]["dt"], color=COLORS["brown"], ls=":", lw=0.9, zorder=0)
        ax.text(0.5, ROWS["Rules v2"]["dt"] + 1.5, "rules + grounder", fontsize=5.5, color=COLORS["brown"])
    ax.set_xscale("log"); ax.set_xlim(0.15, 60)
    ax.set_xticks([0.2, 0.5, 1, 2, 5, 10, 20, 50]); ax.set_xticklabels(["0.2", "0.5", "1", "2", "5", "10", "20", "50"])
    ax.minorticks_off()
    ax.set_xlabel("Parameters (billions, log scale)", fontsize=7.5)
    ax.set_ylabel("Human-Test date+time (%)", fontsize=7.5); ax.set_ylim(0, 100)
    ax.tick_params(labelsize=6.5)
    from matplotlib.lines import Line2D
    ax.legend(handles=[Line2D([], [], marker="o", ls="", ms=4, color=COLORS["orange"], label="LLM, spec prompt"),
                       Line2D([], [], marker="s", ls="", ms=4, color=COLORS["orange"], label="LLM, v2 prompt"),
                       Line2D([], [], marker="^", ls="", ms=4, color=COLORS["purple"], label="LLM spans + our grounder")],
              loc="lower right", fontsize=5.8, frameon=False)
    fig.savefig(f"{OUT}/fig_params.pdf"); plt.close(fig)


def fig_kal():
    """kal = tomorrow vs kal = yesterday, per system."""
    names = [n for n in ("Rules v2", "Duckling (en_US)", "dateparser") if n in ROWS]
    llms = sorted([r for r in REP["rows"] if r["kind"] == "llm" and r.get("mode") in ("few2", "few")],
                  key=lambda r: r["params"])
    seen = set(); keep = []
    for r in llms:
        if r["tag"] in seen and r["mode"] == "few": continue
        seen.add(r["tag"]); keep.append(r["name"])
    b = ours_best()
    names = names + keep + ([b["name"]] if b else [])
    names = [n for n in names if n in ROWS]
    fig, ax = plt.subplots(figsize=(FULL_WIDTH, 2.4))
    x = np.arange(len(names)); w = 0.38
    b1 = ax.bar(x - w / 2, [ROWS[n]["kal_tomorrow"] for n in names], w, color=COLORS["blue"], label="kal = tomorrow")
    b2 = ax.bar(x + w / 2, [ROWS[n]["kal_yesterday"] for n in names], w, color=COLORS["orange"], label="kal = yesterday")
    label_bars(ax, b1, "{:.0f}", 5.5); label_bars(ax, b2, "{:.0f}", 5.5)
    ax.set_xticks(x); ax.set_xticklabels([n.replace(" [few2]", "").replace(" [few]", "*").replace("_", ":") for n in names],
                                         rotation=25, ha="right", fontsize=6.5)
    ax.set_ylabel("Human-Test date-and-time (%)"); ax.set_ylim(0, 110); ax.legend(loc="upper left", ncol=2)
    fig.savefig(f"{OUT}/fig_kal.pdf"); plt.close(fig)


def fig_stress():
    """(a) throughput vs concurrency; (b) sustained-load latency per 30 s window."""
    if not STRESS: return
    fig, axs = plt.subplots(1, 2, figsize=(FULL_WIDTH, 2.8), layout="constrained")
    names = {"rules": ("Rules + grounder", "brown"), "mdistil_v3_int8": ("KalParso-mDistilBERT, int8", "cyan"),
             "xlmr_v3_int8": ("KalParso-XLM-R, int8", "green"), "muril_fp32": ("KalParso-MuRIL, fp32", "blue"),
             "mdistil_fp32": ("mDistilBERT, fp32", "purple"), "xlmr_fp32": ("XLM-R, fp32", "orange")}  # Table 6 rows
    for i, (k, s) in enumerate(sorted((k, v) for k, v in STRESS.items() if k in names)):
        lab, col = names[k]
        c = s.get("conc") or {}
        if len(c) > 1:
            xs = sorted(int(x) for x in c)
            axs[0].plot(xs, [c[str(x)]["throughput_per_s"] for x in xs], marker="o", ms=3, label=lab, color=COLORS[col])
        w = (s.get("sustain") or {}).get("windows_30s_median_ms")
        if w: axs[1].plot(np.arange(len(w)) * 0.5, w, label=lab, color=COLORS[col])
    axs[0].set_xscale("log", base=2); axs[0].set_yscale("log"); axs[0].set_xlabel("Concurrent requests")
    axs[0].set_ylabel("Entries per second (log)")
    axs[0].set_title("(a) Throughput"); axs[1].set_title("(b) Sustained load")
    axs[1].set_yscale("log"); axs[1].set_xlabel("Minutes of back-to-back load"); axs[1].set_ylabel("Median ms per 30 s (log)")
    h, l = axs[0].get_legend_handles_labels()  # one legend under both panels, clear of the plot lines
    fig.legend(h, l, loc="outside lower center", ncol=3, fontsize=6, frameon=False)
    fig.savefig(f"{OUT}/fig_stress.pdf"); plt.close(fig)


def fig_learning_curve():
    pts = {}
    for p in glob.glob(f"{ROOT}/results/kaggle_curve/A2_muril_v3_n*_eqsteps_s*.test_human.jsonl") + glob.glob(f"{ROOT}/results/kaggle_ablate/A2_muril_v3_s*.test_human.jsonl"):
        n = int(p.split("_n")[1].split("_")[0]) if "_n" in os.path.basename(p) else 30000
        pts.setdefault(n, []).append(p)
    if len(pts) < 2: return
    sys.path.insert(0, f"{ROOT}/src")
    from eval_human import load, score
    G = load(f"{ROOT}/data/human/human_test.jsonl")
    xs = sorted(pts); m, s = [], []
    for n in xs:
        v = [score(G, {k: x for k, x in load(p).items() if k in G}, ci=False)["all"]["datetime"] for p in pts[n]]
        m.append(statistics.mean(v)); s.append(statistics.stdev(v) if len(v) > 1 else 0)
    print("curve", {n: (round(a, 1), round(b, 1), len(pts[n])) for n, a, b in zip(xs, m, s)})
    fig, ax = plt.subplots(figsize=(HALF_WIDTH, 2.3))
    ax.errorbar(xs, m, yerr=s, marker="o", color=COLORS["blue"], capsize=2)
    if "Rules v2" in ROWS: ax.axhline(ROWS["Rules v2"]["dt"], color=COLORS["brown"], ls=":", lw=1, label="Rules + grounder")
    ax.set_xscale("log"); ax.set_xlabel("Synth-Train entries (log scale)"); ax.set_ylabel("Human-Test date-and-time (%)")
    ax.legend(loc="lower right", fontsize=6)
    fig.savefig(f"{OUT}/fig_learning_curve.pdf"); plt.close(fig)


def fig_cpu():
    """(a) latency vs ONNX Runtime threads; (b) MuRIL quantization variants (v1 weights, Synth-Test-300)."""
    sys.path.insert(0, f"{ROOT}/src")
    from evaluate import load as load1, score as score1
    G300 = load1(f"{ROOT}/data/test_synth_300.jsonl"); LAT = f"{ROOT}/results/latency"
    med = lambda p: statistics.median(json.loads(l)["ms"] for l in open(p))
    fig, (a, b) = plt.subplots(1, 2, figsize=(FULL_WIDTH, 2.8))
    th = [1, 4, 8]
    for e, lab, col in (("muril", "MuRIL", "blue"), ("xlmr", "XLM-R", "green"), ("mdistil", "mDistilBERT", "cyan")):
        for f, ls, q in (("model", "-", "fp32"), ("model.int8", "--", "int8")):
            a.plot(th, [med(f"{LAT}/lat_routeA_{e}_onnx_{f}_t{t}.jsonl") for t in th], ls, marker="o", ms=4, color=COLORS[col], label=f"{lab} {q}")
    a.set_xticks(th); a.set_xlabel("ONNX Runtime intra-op threads"); a.set_ylabel("Median latency (ms)")
    a.set_title("(a) Latency against threads"); a.legend(ncol=2, fontsize=6.5)
    for (f, lab), col in zip((("model", "fp32"), ("model.int8", "dynamic int8"), ("model.int8pc", "per-channel int8"), ("model.w8", "weight-only 8-bit")),
                             ("blue", "red", "orange", "green")):
        pth = f"{LAT}/lat_routeA_muril_onnx_{f}_t4.jsonl"
        pred = {k: v for k, v in load1(pth).items() if k in G300}
        acc = score1({k: v for k, v in G300.items() if k in pred}, pred)["all"]["full"]; ms = med(pth)
        b.scatter(ms, acc, s=40, color=COLORS[col], zorder=3, edgecolor="white", lw=0.8)
        dx, dy = {"fp32": (-8, 4), "per-channel int8": (8, -10), "weight-only 8-bit": (-8, 6)}.get(lab, (8, -4))
        b.annotate(f"{lab}\n{acc:.1f}%, {ms:.1f} ms", (ms, acc), textcoords="offset points", xytext=(dx, dy), fontsize=6.5,
                   ha="left" if dx > 0 else "right")
        print("quant", lab, round(acc, 1), round(ms, 1))
    b.set_xscale("log"); b.set_xlim(5, 150); b.set_ylim(-5, 100)
    b.set_xlabel("Median latency (ms, log scale)"); b.set_ylabel("Full match (%)")
    b.set_title("(b) MuRIL quantization, 4 threads")
    fig.savefig(f"{OUT}/fig_cpu.pdf"); plt.close(fig)


def fig_accuracy_latency():
    """Human-Test accuracy against median CPU latency, from the CPU table (figures/tab_cpu.tex) plus the cascade.
    Drawn at the width it is shown in the manuscript (0.8 textwidth); each label sits right next to its point."""
    import re
    pts = []
    for line in open(f"{OUT}/tab_cpu.tex"):
        c = [x.strip() for x in line.rstrip(" \\\n").split("&")]
        if len(c) < 5 or c[0] in ("System", ""): continue
        num = lambda x: float(re.sub(r"[^0-9.]", "", x))
        try: pts.append((c[0].replace(", few-shot", ""), num(c[1]), num(c[4])))
        except ValueError: continue
    fig, ax = plt.subplots(figsize=(5.0, 3.1), layout="constrained")
    ax.axvspan(0.02, 100, color=COLORS["blue"], alpha=0.06, lw=0)
    ax.text(0.03, 3, "interactive (< 100 ms)", fontsize=6.5, color=COLORS["blue"])
    # (dx, dy) in points, ha, va: a 3-4 pt gap, on the side with free space
    place = {"Rules + grounder": (4, 0, "left", "center"),
             "KalParso-XLM-R, int8": (0, 5, "center", "bottom"),
             "KalParso-mDistilBERT, int8": (-2, -5, "right", "top"),
             "KalParso-MuRIL, fp32": (2, -5, "left", "top"),
             "gemma4:26b": (4, 0, "left", "center"), "gemma3:27b": (-4, 0, "right", "center"),
             "qwen3:32b": (0, 4, "center", "bottom"), "gpt-oss:20b": (-3, 2, "right", "bottom"),
             "gemma3:12b": (-4, -1, "right", "center"), "qwen3:30b-a3b": (-4, 0, "right", "center"),
             "qwen3.5:4b": (4, 0, "left", "center"), "qwen3:8b": (3, -3, "left", "top"),
             "llama3.1:8b": (-4, 0, "right", "center"), "qwen3.5:0.8b": (4, 0, "left", "center")}
    for name, acc, ms in pts:
        if "fp32" in name and "KalParso" not in name: continue  # v1-weight timing rows of Table 6
        col = COLORS["brown"] if name.startswith("Rules") else COLORS["blue"] if "KalParso" in name else COLORS["orange"]
        mk = "*" if "KalParso" in name else "o"
        ax.scatter(ms, acc, s=55 if mk == "*" else 18, marker=mk, color=col, zorder=3, edgecolor="white", lw=0.5)
        dx, dy, ha, va = place.get(name, (4, 0, "left", "center"))
        ax.annotate(name.replace(", int8", " int8").replace(", fp32", " fp32"), (ms, acc), fontsize=6.5,
                    xytext=(dx, dy), textcoords="offset points", ha=ha, va=va)
    ax.scatter(700, 88.0, s=34, marker="D", color=COLORS["green"], zorder=3, edgecolor="white", lw=0.5)
    ax.annotate("cascade (mean latency)", (700, 88.0), fontsize=6.5, xytext=(0, 5), textcoords="offset points",
                ha="center", va="bottom")
    ax.set_xscale("log"); ax.set_xlim(0.02, 2e5); ax.set_ylim(0, 100)
    ax.set_xlabel("Median CPU latency per entry (ms, log scale)", fontsize=7.5)
    ax.set_ylabel("Human-Test date-and-time (%)", fontsize=7.5); ax.tick_params(labelsize=6.5)
    fig.savefig(f"{OUT}/fig_accuracy_latency.pdf"); plt.close(fig)

ONLY = set(sys.argv[2:])
for f in (fig_params, fig_kal, fig_stress, fig_learning_curve, fig_cpu, fig_accuracy_latency):
    if ONLY and f.__name__ not in ONLY: continue
    try: f(); print("ok", f.__name__)
    except Exception as e: print("skip", f.__name__, e)
