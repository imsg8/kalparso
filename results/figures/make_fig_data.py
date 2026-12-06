"""Fig. 4 (fig_data.pdf): composition of the final v3 synthetic data.
(a) time-expression spans per 100 entries in Synth-Train and Synth-Test, (b) entry types and
difficulty flags in Synth-Train. Reads data/v3/{train,test_synth}.jsonl.
Usage: python results/figures/make_fig_data.py [out_dir]  (default: ~/Desktop/kalparso-manuscript/figures)"""
import collections, json, os, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plot_style import set_plot_style, COLORS, label_bars

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/Desktop/kalparso-manuscript/figures")
load = lambda p: [json.loads(l) for l in open(p)]
train, test = load(f"{ROOT}/data/v3/train.jsonl"), load(f"{ROOT}/data/v3/test_synth.jsonl")

LABELS = [("DAY", "Relative\nday"), ("WD", "Weekday"), ("DATE", "Date"), ("TIME", "Clock\ntime"),
          ("PART", "Part of\nday"), ("DUR", "Duration")]
per100 = lambda rows: (lambda c: [100 * c[k] / len(rows) for k, _ in LABELS])(
    collections.Counter(s["label"] for r in rows for s in r["spans"]))

set_plot_style()
fig, (a, b) = plt.subplots(1, 2, figsize=(6.9, 2.5), gridspec_kw={"width_ratios": [1.35, 1]})
x = range(len(LABELS)); w = 0.38
b1 = a.bar([i - w / 2 for i in x], per100(train), w, color=COLORS["blue"], label=f"Synth-Train (n={len(train):,})")
b2 = a.bar([i + w / 2 for i in x], per100(test), w, color=COLORS["orange"], label=f"Synth-Test (n={len(test):,})")
label_bars(a, b1, fmt="{:.0f}"); label_bars(a, b2, fmt="{:.0f}")
a.set_xticks(list(x)); a.set_xticklabels([l for _, l in LABELS], fontsize=6.5)
a.set_ylabel("Spans per 100 entries"); a.set_ylim(0, 36)
a.set_title("(a) Time-expression types"); a.legend(loc="upper center", ncol=2, fontsize=6.5)

n = len(train)
types = collections.Counter(r["type"] for r in train)
bars = [("Goal", types["goal"], COLORS["blue"]), ("Note", types["note"], COLORS["blue"]),
        ("Reminder", types["reminder"], COLORS["blue"]),
        ("English only", sum(r["flags"]["english"] for r in train), COLORS["orange"]),
        ("Informal spelling", sum(r["flags"]["noisy"] for r in train), COLORS["orange"]),
        ("kal/parso/weekday", sum(r["flags"]["ambiguous"] for r in train), COLORS["orange"]),
        ("Past event", sum(r["direction"] == "past" for r in train), COLORS["orange"])]
hb = b.barh([l for l, _, _ in bars], [v for _, v, _ in bars], color=[c for _, _, c in bars])
for rect, (_, v, _) in zip(hb, bars):
    b.text(rect.get_width() + 150, rect.get_y() + rect.get_height() / 2, f"{100 * v / n:.0f}%", va="center", fontsize=6.5)
b.set_xlim(0, 19000); b.set_xlabel("Training entries")
b.set_title(f"(b) Synth-Train (n={n:,})")
fig.savefig(f"{OUT}/fig_data.pdf", bbox_inches="tight")
print("wrote", f"{OUT}/fig_data.pdf", [f"{v:.1f}" for v in per100(train)], [f"{v:.1f}" for v in per100(test)],
      {l: f"{100 * v / n:.1f}%" for l, v, _ in bars})
