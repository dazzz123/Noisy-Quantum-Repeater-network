"""Illustrate entanglement swapping along a path of length ℓ."""
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch

fig, ax = plt.subplots(figsize=(10, 3.2))
ax.set_xlim(-.65, 10.65)
ax.set_ylim(-1.9, 1.35)
ax.axis("off")
blue = "#155698"
points = [0, 2.2, 4.4, 7.8, 10]
for left, right in zip(points, points[1:]):
    if left == 4.4:
        ax.text(6.1, 0, "⋯", ha="center", va="center", fontsize=22)
        continue
    ax.plot([left,right], [0,0], color=blue, lw=2)
    ax.text((left+right)/2,.22,r"Werner link $\rho_W(p)$",ha="center",fontsize=9)

for x, name in zip(points, ["Source $S$", "Repeater $R_1$", "Repeater $R_2$",
                            r"Repeater $R_{\ell-1}$", "Target $T$"]):
    endpoint = x in (0,10)
    ax.scatter(x,0,s=490,facecolor="#a8d1fa" if endpoint else "#f7a638",
               edgecolor="#122c49",zorder=3)
    ax.text(x,-.42 if endpoint else .5,name,ha="center",fontsize=10)
    if endpoint:
        continue
    ax.plot([x,x],[0,-.48],color="#334455")
    ax.text(x,-.56,"BSM",ha="center",va="center",fontsize=9,
            bbox=dict(boxstyle="round,pad=.25",facecolor="white",edgecolor="#334455"))
    ax.text(x,-.91,r"Sharpness $\lambda$",ha="center",fontsize=9)
    ax.add_patch(FancyArrowPatch((x,-1.02),(10,-.64),arrowstyle="->",
                 mutation_scale=10,linestyle="--",color="#535353",
                 connectionstyle="arc3,rad=.11"))
ax.text(6.1,-.74,"Classical outcomes",ha="center",fontsize=9)
ax.add_patch(FancyArrowPatch((0,-.64),(10,-.64),arrowstyle="-",
             connectionstyle="arc3,rad=.16",color="#bd1524",lw=1.7))
ax.text(5,-1.73,r"End-to-end state $\rho_W(p^\ell\lambda^{\ell-1})$",
        ha="center",fontsize=11)
Path("generated").mkdir(exist_ok=True)
fig.savefig("generated/fig01.png",dpi=240,bbox_inches="tight")
plt.close(fig)
