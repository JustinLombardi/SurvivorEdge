import matplotlib.pyplot as plt
import numpy as np

# Data from results/README.md ("The two LLMs' estimates for the five hidden rows")
rows = [
    ("2023 W7 SEA", 24, 22, 57.6),
    ("2023 W1 BUF", 18, 3, 0.8),
    ("2024 W8 DET", 42, 30, 35.2),
    ("2026 W1 BAL", 21, 6, 0.8),
    ("2026 W6 CHI", 9, 1, 0.2),
]

labels = [r[0] for r in rows][::-1]
codex = [r[1] for r in rows][::-1]
claude = [r[2] for r in rows][::-1]
actual = [r[3] for r in rows][::-1]

paper = "#F0EBDE"
ink = "#1F2BE0"
codex_col = "#5965E8"
claude_col = "#B4532A"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Hanken Grotesk", "DejaVu Sans", "Arial"],
    "text.color": ink,
    "axes.labelcolor": ink,
    "xtick.color": ink,
    "ytick.color": ink,
})

fig, ax = plt.subplots(figsize=(12, 2.35), dpi=220)
fig.patch.set_alpha(0)
ax.set_facecolor("none")

y = np.arange(len(labels))
h = 0.25

b_actual = ax.barh(y + h, actual, height=h, color=ink, label="Actual", zorder=3)
b_codex = ax.barh(y, codex, height=h, color=codex_col, label="Codex guess", zorder=3)
b_claude = ax.barh(y - h, claude, height=h, color=claude_col, label="Claude guess", zorder=3)

for bars in (b_actual, b_codex, b_claude):
    for bar in bars:
        w = bar.get_width()
        ax.text(
            w + 0.8,
            bar.get_y() + bar.get_height() / 2,
            f"{w:g}",
            va="center",
            ha="left",
            fontsize=8.2,
            fontweight="bold",
        )

ax.set_yticks(y)
ax.set_yticklabels(labels, fontsize=10)
ax.set_xlim(0, 64)
ax.set_xlabel("Yahoo pick share (%)", fontsize=9.5, labelpad=3)
ax.tick_params(axis="x", labelsize=8.5, pad=2)
ax.tick_params(axis="y", length=0, pad=4)
ax.grid(axis="x", color=ink, alpha=0.16, linewidth=0.8, zorder=0)
for spine in ("top", "right", "left"):
    ax.spines[spine].set_visible(False)
ax.spines["bottom"].set_color(ink)
ax.spines["bottom"].set_linewidth(1.1)

ax.set_title(
    "Hidden-row estimates vs actual Yahoo pick share",
    fontsize=11.5,
    loc="left",
    pad=8,
    fontweight="bold",
)
ax.legend(
    loc="lower right",
    bbox_to_anchor=(1, 1.02),
    frameon=False,
    fontsize=8.5,
    ncol=3,
    handlelength=1.2,
    columnspacing=1.0,
)

fig.tight_layout(pad=0.35)
fig.savefig(
    r"C:\Users\arnol\AppData\Local\Temp\opencode\SurvivorEdge\slides\hidden_rows_chart.png",
    transparent=True,
    bbox_inches="tight",
)
print("saved")
