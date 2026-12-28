"""Plot the manuscript figure from the repository root."""
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import Arc
import numpy as np
def show_routes():
    """Match the four illustrated source-target paths on page 4."""
    fig, axes = plt.subplots(2, 2, figsize=(10, 7.6), gridspec_kw={"width_ratios":[1.5,1]})
    def circle(i, n, start=90):
        theta = np.deg2rad(start-i*360/n)
        return (np.cos(theta), np.sin(theta))

    layouts = [
        ("Chain", {i:(i-1,0) for i in range(1,9)}, [(i,i+1) for i in range(1,8)],
         list(range(1,9)), (3.5,0,7,3.7), (3.5,2.08)),
        ("Star", {1:(0,0), **{i:circle(i-2,7) for i in range(2,9)}},
         [(1,i) for i in range(2,9)], [8,1,3], (0,.624,1.564,1.78), (0,1.69)),
        ("Intermediate flower", {1:(0,0),2:(-.65,1),3:(-1.25,0),4:(-.65,-1),
         **{i:(i-4,0) for i in range(5,9)}}, [(1,2),(1,3),(1,4),(1,5),(5,6),(6,7),(7,8)],
         [2,1,5,6,7,8], (1.675,.5,4.76,2.35), (1.7,1.0)),
        ("Ring", {i:circle(i-1,8) for i in range(1,9)},
         [(i,i%8+1) for i in range(1,9)], [1,2,3,4,5], (0,0,.84,2), (.02,0))]
    for j,(ax, (title, points, links, route, arc, label)) in enumerate(zip(axes.flat,layouts)):
        ax.axis("off")
        ax.set_aspect("equal")
        ax.set_xlim((-1.65, 8) if j%2==0 else (-1.65,1.65))
        ax.set_ylim((-1.2,2.4) if j==0 else (-1.35,1.95))
        used = {frozenset(pair) for pair in zip(route,route[1:])}
        for u,v in links:
            ax.annotate("",points[u],points[v], arrowprops=dict(
                arrowstyle="<|-|>",color="#484848",lw=1.25,shrinkA=11,shrinkB=11,
                linestyle="solid" if frozenset((u,v)) in used else "dotted"))
        for i,(x,y) in points.items():
            end = i in (route[0],route[-1])
            fill = "#43aafa" if end else "#fc7975" if i in route else "#dedede"
            ax.scatter(x,y,s=360,facecolor=fill,edgecolor="#222",zorder=3)
            ax.text(x,y,str(i),ha="center",va="center",weight="bold",fontsize=9,zorder=4)
            if i in route:
                rank = route.index(i)
                role = "S" if rank==0 else "T" if end else f"R{rank}"
                dx,dy = (0,-.43) if j%2==0 else (.39 if x>=0 else -.39,0)
                if j==2 and i==2:
                    dx,dy = -.47,0
                if j==3 and i in (1,5):
                    dx,dy = -.38, .16 if i==1 else -.16
                ax.text(x+dx,y+dy,role,ha="center",va="center",fontsize=8)
        if j==2:
            theta = np.linspace(0, np.pi, 100)
            ax.plot(1.675+2.325*np.cos(theta), .5-.5*np.cos(theta)+1.1*np.sin(theta),
                    color="black",lw=.8)
        else:
            ax.add_patch(Arc(arc[:2],*arc[2:],theta1=90 if j==3 else 0,
                             theta2=270 if j==3 else 180,lw=.8))
        via = ", ".join(map(str,route[1:-1]))
        if j==2:
            label = (1.7,.74)
        ax.text(*label,("Entanglement established" + ("\n" if j>=2 else " ") + "via "+via),
                ha="center",va="center",fontsize=8 if j!=3 else 6.6)
        ax.text(.5,-.04,f"({chr(97+j)}) {title}",transform=ax.transAxes,ha="center")
        ax.text(.5,-.1,"one loop" if j==3 else "loopless",transform=ax.transAxes,ha="center",fontsize=8)
    fig.subplots_adjust(hspace=.25,wspace=.08,bottom=.08,top=.98,left=.03,right=.98)
    fig.savefig("generated/fig02.png",dpi=240)
    plt.close(fig)


show_routes()
