"""Shared figure style for the KalParso figures, matching the NVDA plot_style.py:
same palette, dashed light grid, no top/right spines, 300 DPI. Font sizes are scaled for
column-width figures (the NVDA style was set for 16x10 in figures)."""
import matplotlib.pyplot as plt

# ─── Consistent Color Palette ─────────────────────────────────────────
COLORS = {
    "blue":    "#1f77b4",
    "orange":  "#ff7f0e",
    "green":   "#2ca02c",
    "red":     "#d62728",
    "purple":  "#9467bd",
    "brown":   "#8c564b",
    "grey":    "#7f7f7f",
    "cyan":    "#17becf",
    "fill":    "#aec7e8",
}

# One colour per system family, used in every figure
SYSTEM_COLORS = {
    "baseline": COLORS["grey"],
    "rules":    COLORS["brown"],
    "fewshot":  COLORS["orange"],
    "routeB":   COLORS["purple"],
    "routeA":   COLORS["blue"],
    "muril":    COLORS["blue"],
    "xlmr":     COLORS["green"],
    "mdistil":  COLORS["cyan"],
    "learned":  COLORS["blue"],
    "ruletense": COLORS["orange"],
}

FULL_WIDTH = 7.0    # inches, two-column text width
HALF_WIDTH = 3.5    # inches, one column
DPI = 300


def set_plot_style():
    plt.rcParams['figure.dpi'] = DPI
    plt.rcParams['savefig.dpi'] = DPI
    plt.rcParams['font.family'] = 'DejaVu Sans'

    # Title and label fonts
    plt.rcParams['axes.titlesize'] = 10
    plt.rcParams['axes.labelsize'] = 9
    plt.rcParams['figure.titlesize'] = 11

    # Tick fonts
    plt.rcParams['xtick.labelsize'] = 8
    plt.rcParams['ytick.labelsize'] = 8

    # Legend font
    plt.rcParams['legend.fontsize'] = 7.5
    plt.rcParams['legend.framealpha'] = 0.9
    plt.rcParams['legend.edgecolor'] = '#cccccc'

    # Line width and grid
    plt.rcParams['lines.linewidth'] = 1.5
    plt.rcParams['axes.grid'] = True
    plt.rcParams['axes.axisbelow'] = True
    plt.rcParams['grid.alpha'] = 0.3
    plt.rcParams['grid.linestyle'] = '--'
    plt.rcParams['grid.color'] = '#cccccc'

    # Tight layout automatically
    plt.rcParams['figure.autolayout'] = True

    # Spine styling
    plt.rcParams['axes.spines.top'] = False
    plt.rcParams['axes.spines.right'] = False

    # Embed TrueType fonts in PDFs (journal requirement)
    plt.rcParams['pdf.fonttype'] = 42
    plt.rcParams['ps.fonttype'] = 42


def label_bars(ax, bars, fmt="{:.1f}", fontsize=6.5, pad=0.8):
    """Write each bar's value just above it, as in the NVDA figures."""
    for b in bars:
        h = b.get_height()
        ax.text(b.get_x() + b.get_width() / 2, h + pad, fmt.format(h),
                ha="center", va="bottom", fontsize=fontsize)


def add_metric_box(ax, metrics_dict, loc="upper left"):
    """Translucent text box with key metrics (same as the NVDA helper)."""
    text = "\n".join([f"{k}: {v:.1f}" if isinstance(v, float) else f"{k}: {v}"
                      for k, v in metrics_dict.items()])
    loc_map = {
        "upper left":  (0.02, 0.98, "top", "left"),
        "upper right": (0.98, 0.98, "top", "right"),
        "lower left":  (0.02, 0.02, "bottom", "left"),
        "lower right": (0.98, 0.02, "bottom", "right"),
    }
    x, y, va, ha = loc_map.get(loc, loc_map["upper left"])
    ax.text(x, y, text, transform=ax.transAxes, fontsize=7, verticalalignment=va,
            horizontalalignment=ha, family="monospace",
            bbox=dict(boxstyle="round,pad=0.4", facecolor="white", edgecolor="#cccccc", alpha=0.85))


def save(fig, out_dir, name):
    """Every figure is written twice: vector PDF for LaTeX and a 300 DPI PNG."""
    fig.savefig(f"{out_dir}/{name}.pdf", bbox_inches="tight")
    fig.savefig(f"{out_dir}/{name}.png", dpi=DPI, bbox_inches="tight")
    plt.close(fig)
