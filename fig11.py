"""Plot the manuscript figure from the repository root."""
from pathlib import Path
Path("generated").mkdir(exist_ok=True)
import math

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, Rectangle


OUT = Path("generated")
OUT.mkdir(parents=True, exist_ok=True)

mpl.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 8.2,
        "axes.titlesize": 10.0,
        "axes.titleweight": "semibold",
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "svg.fonttype": "none",
        "mathtext.fontset": "dejavusans",
    }
)

EDGE = "#4D5662"
USER_FILL = "#2C7DA0"
USER_EDGE = "#174F69"
CRITICAL = "#D99A00"
PERIPHERAL = "#A9ADB3"
BADGE = "#C62828"
TEXT = "#1D232A"
CMAP = mpl.colormaps["YlOrBr"]
NORM = mpl.colors.Normalize(0.0, 1.0)


def setup_axis(ax):
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_facecolor("none")


def edge(ax, a, b):
    ax.plot([a[0], b[0]], [a[1], b[1]], color=EDGE, lw=1.45,
            solid_capstyle="round", zorder=1)


def user_node(ax, xy, label, size=0.30):
    x, y = xy
    ax.add_patch(
        Rectangle(
            (x - size / 2, y - size / 2), size, size,
            facecolor=USER_FILL, edgecolor=USER_EDGE, lw=1.25, zorder=5
        )
    )
    ax.text(x, y, "U", ha="center", va="center", color="white",
            fontsize=7.2, fontweight="bold", zorder=6)
    ax.text(x, y - size / 2 - 0.10, label, ha="center", va="top",
            fontsize=6.8, color=USER_EDGE, zorder=6)


def bsm_node(ax, xy, value, label, critical=False, badge=None,
             radius=0.255, label_offset=(0.0, -0.39)):
    x, y = xy
    outer = Circle(
        (x, y), radius + 0.075, fill=False,
        edgecolor=CRITICAL if critical else PERIPHERAL,
        lw=2.0 if critical else 1.45,
        linestyle="-" if critical else (0, (3.2, 2.2)), zorder=3
    )
    ax.add_patch(outer)
    fill = CMAP(NORM(value))
    ax.add_patch(Circle((x, y), radius, facecolor=fill,
                        edgecolor="white", lw=1.1, zorder=4))
    fg = "white" if value >= 0.62 else TEXT
    ax.text(x, y, f"{value:.2f}", ha="center", va="center",
            fontsize=6.5, fontweight="bold", color=fg, zorder=6)
    ax.text(x + label_offset[0], y + label_offset[1], label,
            ha="center", va="center", fontsize=6.7, color=EDGE, zorder=6)
    if badge is not None:
        bx, by = x, y + radius + .21
        ax.add_patch(Circle((bx, by), 0.095, facecolor=BADGE,
                            edgecolor="white", lw=0.9, zorder=8))
        ax.text(bx, by, str(badge), ha="center", va="center",
                fontsize=6.1, color="white", fontweight="bold", zorder=9)


def panel_heading(ax, title, uniform, heterogeneous, saving):
    ax.text(0.5, 1.04, title, transform=ax.transAxes, ha="center",
            va="bottom", fontsize=10.0, fontweight="bold", color=TEXT)
    ax.text(
        0.5, 0.985,
        rf"uniform $\lambda^*={uniform:.3f}$   $\vert$   "
        rf"heterogeneous $\bar{{\lambda}}={heterogeneous:.3f}$   $\vert$   "
        rf"saving ${saving}\%$",
        transform=ax.transAxes, ha="center", va="bottom",
        fontsize=7.6, color=EDGE,
    )


def assigned(name):
    if "allocations" in globals():
        return allocations[name][1]
    from provision import allocate
    return allocate(name)[2]


def draw_star(ax):
    setup_axis(ax)
    panel_heading(ax, "(b) Star", 0.431, 0.431, 0)
    center = (0.0, -0.03)
    angles = [-90, -38.6, 12.8, 64.3, 115.7, 167.1, -141.4]
    leaves = [(1.22 * math.cos(math.radians(a)),
               1.22 * math.sin(math.radians(a)) - 0.03) for a in angles]
    for p in leaves:
        edge(ax, center, p)
    bsm_node(ax, center, assigned("Star")[0], r"$u_0$", critical=True,
             radius=0.27, label_offset=(0, -0.43))
    for i, p in enumerate(leaves, start=1):
        user_node(ax, p, rf"$u_{i}$", size=0.27)
    ax.set_xlim(-1.65, 1.65)
    ax.set_ylim(-1.55, 1.55)


def draw_chain(ax):
    setup_axis(ax)
    panel_heading(ax, "(a) Chain", 0.820, 0.763, 7)
    xs = [-1.72, -1.23, -0.74, -0.25, 0.25, 0.74, 1.23, 1.72]
    pts = [(x, -0.02) for x in xs]
    for a, b in zip(pts[:-1], pts[1:]):
        edge(ax, a, b)
    user_node(ax, pts[0], r"$u_0$", size=0.27)
    user_node(ax, pts[-1], r"$u_7$", size=0.27)
    vals = assigned("Chain")
    ranks = [None, 3, 1, 2, 4, None]
    for j, (p, val, rank) in enumerate(zip(pts[1:-1], vals, ranks), start=1):
        bsm_node(ax, p, val, rf"$u_{j}$", critical=(rank is not None),
                 badge=rank, radius=0.17, label_offset=(0, -0.34))
    ax.set_xlim(-1.95, 1.95)
    ax.set_ylim(-1.30, 1.30)


def draw_ring(ax):
    setup_axis(ax)
    panel_heading(ax, "(d) Ring", 0.622, 0.531, 15)
    angles = [90, 45, 0, -45, -90, -135, 180, 135]
    pts = [(1.08 * math.cos(math.radians(a)),
            1.08 * math.sin(math.radians(a)) - 0.08) for a in angles]
    for i in range(8):
        edge(ax, pts[i], pts[(i + 1) % 8])
    vals = assigned("Ring")
    for i, (p, val) in enumerate(zip(pts, vals)):
        # Radial label displacement keeps identifiers clear of the cycle.
        n = math.hypot(p[0], p[1] + 0.08)
        off = (0.40 * p[0] / n, 0.40 * (p[1] + 0.08) / n)
        bsm_node(ax, p, val, rf"$u_{i}$", critical=(2 <= i <= 5),
                 radius=0.215, label_offset=(off[0], off[1]))
    ax.set_xlim(-1.60, 1.60)
    ax.set_ylim(-1.55, 1.55)


def draw_flower(ax):
    setup_axis(ax)
    panel_heading(ax, r"(c) Intermediate flower $\mathrm{IF}_2$", 0.706, 0.496, 30)
    y = -0.02
    positions = {
        "u0": (-1.62, y), "u1": (-1.02, y), "u2": (-0.34, y),
        "u3": (0.34, y), "u4": (1.02, y), "u5": (1.62, y),
        "u6": (-1.02, 1.02), "u7": (-1.02, -1.06),
    }
    for a, b in [("u0", "u1"), ("u1", "u2"), ("u2", "u3"),
                 ("u3", "u4"), ("u4", "u5"), ("u1", "u6"),
                 ("u1", "u7")]:
        edge(ax, positions[a], positions[b])
    for key in ["u0", "u5", "u6", "u7"]:
        idx = key[1:]
        user_node(ax, positions[key], rf"$u_{idx}$", size=0.27)
    vals = dict(zip(["u1", "u2", "u3", "u4"], assigned("Flower2")))
    for key in ["u1", "u2", "u3", "u4"]:
        idx = key[1:]
        bsm_node(ax, positions[key], vals[key], rf"$u_{idx}$",
                 critical=key in {"u1", "u2"}, radius=0.235,
                 label_offset=(0, -0.39))
    ax.set_xlim(-1.95, 1.95)
    ax.set_ylim(-1.45, 1.45)


fig, axs = plt.subplots(2, 2, figsize=(7.25, 6.05), facecolor="none")
draw_chain(axs[0, 0])
draw_star(axs[0, 1])
draw_flower(axs[1, 0])
draw_ring(axs[1, 1])

fig.suptitle("Topology-aware placement of BSM hardware",
             x=0.46, y=0.985, fontsize=12.4, fontweight="bold", color=TEXT)
fig.text(0.46, 0.943,
         r"$N=8$, $p=0.70$; node fill encodes the optimised BSM sharpness $\lambda_k^*$",
         ha="center", va="center", fontsize=8.5, color=EDGE)

sm = mpl.cm.ScalarMappable(norm=NORM, cmap=CMAP)
cax = fig.add_axes([0.14, 0.075, 0.64, 0.022])
cb = fig.colorbar(sm, cax=cax, orientation="horizontal",
                  ticks=[0, 0.25, 0.5, 0.75, 1.0])
cb.set_label(r"Optimised BSM sharpness $\lambda_k^*$", fontsize=8.0, labelpad=3)
cb.ax.tick_params(labelsize=7.2, length=2.5, pad=2)
cb.outline.set_linewidth(0.7)

legend_handles = [
    Line2D([0], [0], marker="s", markersize=7.5, linestyle="none",
           markerfacecolor=USER_FILL, markeredgecolor=USER_EDGE,
           label="end node (no BSM)"),
    Line2D([0], [0], marker="o", markersize=8, linestyle="none",
           markerfacecolor=CMAP(0.7), markeredgecolor=CRITICAL,
           markeredgewidth=2, label="critical BSM node"),
    Line2D([0], [0], marker="o", markersize=8, linestyle="none",
           markerfacecolor=CMAP(0.18), markeredgecolor=PERIPHERAL,
           markeredgewidth=1.5, label="peripheral BSM node"),
    Line2D([0], [0], marker="o", markersize=6, linestyle="none",
           markerfacecolor=BADGE, markeredgecolor="white",
           label="chain upgrade rank"),
]
fig.legend(handles=legend_handles, loc="lower left", bbox_to_anchor=(0.795, 0.061),
           frameon=False, fontsize=7.0, handletextpad=0.5, labelspacing=0.55,
           borderaxespad=0.0)

fig.subplots_adjust(left=0.035, right=0.965, top=0.89, bottom=0.135,
                    wspace=0.10, hspace=0.26)

base = OUT / "network_bsm_placement_publication"
fig.savefig(base.with_suffix(".png"), dpi=600, transparent=True,
            bbox_inches="tight", pad_inches=0.04)
fig.savefig(base.with_suffix(".pdf"), transparent=True,
            bbox_inches="tight", pad_inches=0.04)
fig.savefig(base.with_suffix(".svg"), transparent=True,
            bbox_inches="tight", pad_inches=0.04)
fig.savefig(OUT / "network_bsm_placement_publication_white.png", dpi=400,
            facecolor="white", bbox_inches="tight", pad_inches=0.04)
plt.close(fig)
