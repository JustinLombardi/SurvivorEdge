import matplotlib.pyplot as plt
import numpy as np

# Data from results/README.md ("LLM recommendation comparison"), 2026 Weeks 1-9
# Both paths start from the same raw baseline (5.3896).
stages = ["Baseline", "Cleaning", "Transformation", "Feature selection"]
codex = [5.3896, 5.3920, 3.7938, 3.2375]
claude = [5.3896, 5.3898, 4.7861, 3.9819]

ink = "#1F2BE0"
claude_col = "#B4532A"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Hanken Grotesk", "DejaVu Sans", "Arial"],
    "text.color": ink,
    "axes.labelcolor": ink,
    "xtick.color": ink,
    "ytick.color": ink,
})

x = np.arange(len(stages))

fig, ax = plt.subplots(figsize=(7.2, 2.75), dpi=220)
fig.patch.set_alpha(0)
ax.set_facecolor("none")

# Codex: solid cobalt with filled markers; Claude: dashed rust with hollow markers
ax.plot(
    x, codex, color=ink, linewidth=2.4, marker="o", markersize=6.5,
    markerfacecolor=ink, markeredgecolor=ink, markeredgewidth=1.6,
    label="Codex", zorder=3, clip_on=False,
)
ax.plot(
    x, claude, color=claude_col, linewidth=2.0, linestyle=(0, (5, 3)),
    marker="o", markersize=6.5, markerfacecolor="none",
    markeredgecolor=claude_col, markeredgewidth=1.8,
    label="Claude", zorder=4, clip_on=False,
)

ax.set_xticks(x)
ax.set_xticklabels(stages, fontsize=11.5)
ax.set_xlim(-0.08, 3.42)
ax.set_ylim(2.95, 5.95)
ax.set_yticks([3.0, 3.5, 4.0, 4.5, 5.0, 5.5])

ax.tick_params(axis="y", labelsize=10.5)
ax.tick_params(axis="x", length=0, pad=4)
ax.grid(axis="y", color=ink, alpha=0.14, linewidth=0.7, zorder=0)
for spine in ("top", "right", "left"):
    ax.spines[spine].set_visible(False)
ax.spines["bottom"].set_color(ink)
ax.spines["bottom"].set_linewidth(1.1)

def dot_label(px, py, text, color, dx, dy, ha):
    ax.annotate(
        text, (px, py), xytext=(dx, dy), textcoords="offset points",
        color=color, fontsize=11.4, fontweight="bold", ha=ha, va="center",
        zorder=7,
    )

# Point labels
dot_label(0, 5.3896, "5.3896", ink, 0, 11, "center")
dot_label(1, 5.3920, "5.3920", ink, 0, 11, "center")
dot_label(1, 5.3898, "5.3898", claude_col, -8, -13, "right")
dot_label(2, 3.7938, "3.7938", ink, -9, -12, "right")
dot_label(2, 4.7861, "4.7861", claude_col, 0, 12, "center")

# Endpoint labels with total cumulative gain
dot_label(3, 3.2375, "3.2375  (-2.1521 total)", ink, 10, -1, "left")
dot_label(3, 3.9819, "3.9819  (-1.4077 total)", claude_col, 10, 1, "left")

# Highlight final-step increments (Claude's feature step is larger)
ax.text(
    2.62, 3.445 + 0.14, "-0.5563", color=ink, fontsize=10.5,
    fontweight="bold", ha="center", va="bottom", zorder=7,
)
ax.text(
    2.48, 4.39 + 0.15, "-0.8042", color=claude_col, fontsize=10.5,
    fontweight="bold", ha="center", va="bottom", zorder=7,
)

ax.set_title(
    "2026 test (Weeks 1-9): cumulative RMSE in pp (lower is better)",
    fontsize=13.0, loc="left", pad=8, fontweight="bold", color=ink,
)
ax.legend(
    loc="upper right", bbox_to_anchor=(1.0, 1.01), frameon=False,
    fontsize=11.2, ncol=2, handlelength=1.8, columnspacing=1.1,
    labelcolor=ink,
)

fig.tight_layout(pad=0.35)
fig.savefig(
    r"C:\Users\arnol\AppData\Local\Temp\opencode\SurvivorEdge\slides\s6_progress_chart.png",
    transparent=True,
    bbox_inches="tight",
)
print("saved")


